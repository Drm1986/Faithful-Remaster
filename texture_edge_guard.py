"""Native ComfyUI wrap context, exact crop and baseline edge protection.

Repeat mode is an explicit assertion by the caller that the input is periodic.
Atlas mode requires a supplied white=protect UV mask; no UV topology is guessed.
"""
from PIL import Image, ImageChops, ImageStat
from seedvr2_workflow import build_graph


def build_guarded_graph(width, height, *, mode='border', scale=4, context=16,
                        border=16, feather=32, seed=42, uv_mask=False):
    values = (width, height, scale, context, border, feather)
    if any(isinstance(v, bool) or not isinstance(v, int) for v in values):
        raise ValueError('Dimensions and guard parameters must be integers')
    if mode not in ('border', 'repeat', 'atlas'):
        raise ValueError('Choose border, repeat or atlas protection')
    if width < 8 or height < 8 or not 1 <= scale <= 8:
        raise ValueError('Unsupported texture dimensions / scale')
    tw, th = width*scale, height*scale
    if border < 1 or feather < 0 or 2*(border+feather) >= min(tw, th):
        raise ValueError('Guard / feather leaves no editable interior')
    if mode == 'atlas' and not uv_mask:
        raise ValueError('Atlas protection requires an explicit UV protection mask')
    if mode == 'repeat' and not (8 <= context <= min(width,height)//2 and context % 8 == 0):
        raise ValueError('Repeat context must be a multiple of 8 within half the source short edge')
    g = build_graph(seed=seed, scale=scale)
    wrap = context if mode == 'repeat' else 0
    if wrap:
        p = wrap
        g['20'] = {'class_type':'ImagePadForOutpaint','inputs':{
            'image':['1',0],'left':p,'top':p,'right':p,'bottom':p,'feathering':0}}
        # Eight opposite-side crops fill every pad pixel, including corners.
        regions = [
            (width-p,0,p,height,0,p), (0,0,p,height,width+p,p),
            (0,height-p,width,p,p,0), (0,0,width,p,p,height+p),
            (width-p,height-p,p,p,0,0), (0,height-p,p,p,width+p,0),
            (width-p,0,p,p,0,height+p), (0,0,p,p,width+p,height+p),
        ]
        previous = '20'
        for i,(sx,sy,cw,ch,dx,dy) in enumerate(regions):
            crop, composite = str(21+i), str(29+i)
            g[crop] = {'class_type':'ImageCrop','inputs':{
                'image':['1',0],'width':cw,'height':ch,'x':sx,'y':sy}}
            g[composite] = {'class_type':'ImageCompositeMasked','inputs':{
                'destination':[previous,0],'source':[crop,0],'x':dx,'y':dy,'resize_source':False}}
            previous = composite
        g['2']['inputs']['image'] = [previous,0]
    g['12'] = {'class_type':'ImageCrop','inputs':{'image':['11',0],
        'width':tw,'height':th,'x':wrap*scale,'y':wrap*scale}}
    g['40'] = {'class_type':'LoadImage','inputs':{'image':'baseline.png'}}
    g['41'] = {'class_type':'ImageScale','inputs':{'image':['40',0],
        'upscale_method':'lanczos','width':tw,'height':th,'crop':'disabled'}}
    g['42'] = {'class_type':'SolidMask','inputs':{'value':0.0,'width':tw,'height':th}}
    g['43'] = {'class_type':'SolidMask','inputs':{'value':1.0,'width':tw-2*border,'height':th-2*border}}
    g['44'] = {'class_type':'FeatherMask','inputs':{
        'mask':['43',0],'left':feather,'top':feather,'right':feather,'bottom':feather}}
    g['45'] = {'class_type':'MaskComposite','inputs':{
        'destination':['42',0],'source':['44',0],'x':border,'y':border,'operation':'add'}}
    editable = '45'
    if uv_mask:
        g['46'] = {'class_type':'LoadImage','inputs':{'image':'uv_white_protect.png'}}
        g['47'] = {'class_type':'ImageScale','inputs':{'image':['46',0],
            'upscale_method':'nearest-exact','width':tw,'height':th,'crop':'disabled'}}
        g['48'] = {'class_type':'ImageToMask','inputs':{'image':['47',0],'channel':'red'}}
        g['49'] = {'class_type':'InvertMask','inputs':{'mask':['48',0]}}
        g['50'] = {'class_type':'MaskComposite','inputs':{
            'destination':['45',0],'source':['49',0],'x':0,'y':0,'operation':'multiply'}}
        editable = '50'
    g['60'] = {'class_type':'ImageCompositeMasked','inputs':{'destination':['41',0],
        'source':['12',0],'x':0,'y':0,'resize_source':False,'mask':[editable,0]}}
    g['4']['inputs']['images'] = ['60',0]
    # Save evidence from this SAME inference, avoiding a second random run.
    g['61'] = {'class_type':'SaveImage','inputs':{'images':['12',0],'filename_prefix':'guard_raw'}}
    g['62'] = {'class_type':'SaveImage','inputs':{'images':['41',0],'filename_prefix':'guard_baseline'}}
    g['64'] = {'class_type':'MaskToImage','inputs':{'mask':[editable,0]}}
    g['63'] = {'class_type':'SaveImage','inputs':{'images':['64',0],'filename_prefix':'guard_mask'}}
    titles = {'1':'Original dump','2':'4x appearance input','12':'Exact original extent / no padding',
              '40':'Current output baseline','41':'Baseline at comparison resolution',
              '43':'Editable interior only','44':'Soft transition inside guard','45':'Outer border stays baseline',
              '46':'UV mask: WHITE protects / BLACK edits','60':'Baseline-protected candidate',
              '4':'FINAL protected preview','61':'Raw crop (diagnostic)','62':'Comparison baseline','63':'Editable mask'}
    for key,node in g.items():
        node['_meta'] = {'title':titles.get(key,node['class_type'])}
    return g


def edge_report(reference, candidate, border):
    with Image.open(reference) as b, Image.open(candidate) as c:
        if b.size != c.size:
            raise ValueError('Reference and candidate dimensions must match exactly')
        b, c = b.convert('RGB'), c.convert('RGB')
    width, height = b.size
    if not 0 < border*2 < min(width,height):
        raise ValueError('Invalid edge guard width')
    boxes = {'left':(0,0,border,height),'right':(width-border,0,width,height),
             'top':(0,0,width,border),'bottom':(0,height-border,width,height)}
    sides = {}
    for key,box in boxes.items():
        diff = ImageChops.difference(b.crop(box),c.crop(box))
        sides[key] = {'exact':diff.getbbox() is None,
                      'max_delta':max(v[1] for v in diff.getextrema())}
    def seam(im):
        x = ImageChops.difference(im.crop((0,0,1,im.height)),im.crop((im.width-1,0,im.width,im.height)))
        y = ImageChops.difference(im.crop((0,0,im.width,1)),im.crop((0,im.height-1,im.width,im.height)))
        return (sum(ImageStat.Stat(x).mean)+sum(ImageStat.Stat(y).mean))/6
    mips = []
    for level in range(7):
        size = (max(1,width//(2**level)),max(1,height//(2**level)))
        bm, cm = b.resize(size,Image.Resampling.BOX), c.resize(size,Image.Resampling.BOX)
        mips.append({'level':level,'size':size,'baseline_seam':round(seam(bm),5),
                     'candidate_seam':round(seam(cm),5)})
    return {'edge_pixels_exact':all(v['exact'] for v in sides.values()),'sides':sides,'box_mip_seams':mips}


def quality_report(reference, raw, candidate, editable_mask):
    """Conservative image diagnostics; edge protection is not quality approval."""
    import material_synthesis_v2 as v2
    with Image.open(reference) as b,Image.open(raw) as p,Image.open(candidate) as c,Image.open(editable_mask) as mask:
        if len({b.size,p.size,c.size,mask.size}) != 1:
            raise ValueError('Quality comparison dimensions must match')
        report=v2._metrics(b,p,c,mask.convert('L'))
        loss=0.0
        for y in range(0,b.height,64):
            for x in range(0,b.width,64):
                box=(x,y,min(x+64,b.width),min(y+64,b.height))
                before,after=v2._hf_energy(b.crop(box)),v2._hf_energy(c.crop(box))
                if before > 0.5 and after < before-max(0.02,before*0.01):
                    loss=max(loss,before-after)
        report['worst_local_detail_loss']=round(loss,4)
        if loss:
            report['warnings'].append('Local fine-detail regression')
            report['recommendation']='Keep baseline'
        report['mask_note']='Editable coverage only; not proof that these regions are safe to alter'
    return report


def export_ui(g):
    """Editable native-node JSON; dimensions are explicit for this source size."""
    outputs = {'LoadImage':['IMAGE','MASK'],'ImageScaleBy':['IMAGE'],'SeedVR2Preprocess':['IMAGE'],
        'SaveImage':[],'VAEEncodeTiled':['LATENT'],'KSampler':['LATENT'],'UNETLoader':['MODEL'],
        'VAELoader':['VAE'],'SeedVR2Conditioning':['CONDITIONING','CONDITIONING'],'VAEDecodeTiled':['IMAGE'],
        'SeedVR2PostProcessing':['IMAGE'],'ImageCrop':['IMAGE'],'ImagePadForOutpaint':['IMAGE','MASK'],
        'ImageCompositeMasked':['IMAGE'],'ImageScale':['IMAGE'],'SolidMask':['MASK'],'FeatherMask':['MASK'],
        'MaskComposite':['MASK'],'ImageToMask':['MASK'],'InvertMask':['MASK'],'MaskToImage':['IMAGE']}
    outputs.update({'GrowMask':['MASK'],'JoinImageWithAlpha':['IMAGE']})
    outputs.update({'ThresholdMask':['MASK'],'ImageBlur':['IMAGE'],'GetImageSize':['INT','INT','INT']})
    outputs.update({'UpscaleModelLoader':['UPSCALE_MODEL'],'ImageUpscaleWithModel':['IMAGE']})
    nodes, links, by_id, levels, rows = [], [], {}, {}, {}
    def depth(key):
        if key not in levels:
            dependencies=[str(v[0]) for v in g[key]['inputs'].values() if isinstance(v,list)]
            levels[key]=1+max((depth(k) for k in dependencies),default=-1)
        return levels[key]
    for order,(key,item) in enumerate(g.items()):
        kind=item['class_type']; d=depth(key); row=rows.get(d,0); rows[d]=row+1
        widgets=[v for v in item['inputs'].values() if not isinstance(v,list)]
        if kind=='KSampler':widgets.insert(1,'fixed')
        if kind=='LoadImage':widgets.append('image')
        node={'id':int(key),'type':kind,'pos':[d*390,row*290],'size':[350,240],
              'flags':{},'order':order,'mode':0,'inputs':[],
              'outputs':[{'name':t,'type':t,'links':[]} for t in outputs[kind]],
              'properties':{'Node name for S&R':kind},'widgets_values':widgets,
              'title':item.get('_meta',{}).get('title',kind)}
        for name,value in item['inputs'].items():
            if not isinstance(value,list):continue
            origin,slot=str(value[0]),value[1]
            output_type=outputs[g[origin]['class_type']][slot]; link=len(links)+1
            links.append([link,int(origin),slot,int(key),len(node['inputs']),output_type])
            node['inputs'].append({'name':name,'type':output_type,'link':link})
            if output_type in ('INT','FLOAT','BOOLEAN','STRING','COMBO'):
                node['inputs'][-1]['widget']={'name':name}
        nodes.append(node);by_id[key]=node
    for link,origin,slot,_,_,_ in links:
        by_id[str(origin)]['outputs'][slot]['links'].append(link)
    return {'last_node_id':max(map(int,g)),'last_link_id':len(links),'nodes':nodes,'links':links,
            'groups':[],'config':{},'extra':{'ds':{'scale':0.3,'offset':[30,30]}},'version':0.4}
