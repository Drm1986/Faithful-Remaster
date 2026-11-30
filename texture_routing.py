"""User-selected source-size routing; independent of model inference."""
MODES=('Clean Heart','Strong Believer','Fruitful Seed')


def settings(cfg):
    enabled=bool(cfg.get('size_routing_enabled',False))
    limit=cfg.get('size_routing_threshold',64)
    fallback=cfg.get('size_routing_fallback','Strong Believer')
    if enabled:
        try:valid=not isinstance(limit,bool) and str(limit).strip()==str(int(limit)) and 1<=int(limit)<=4096
        except (ValueError,TypeError,OverflowError):valid=False
        if not valid:
            raise ValueError('Routing threshold must be a whole number from 1 to 4096 source pixels')
        if fallback not in MODES:raise ValueError('Choose one of the three fallback workflows')
    return enabled,int(limit) if enabled else 64,fallback


def choose(main,cfg,size):
    enabled,limit,fallback=settings(cfg)
    if not enabled:return main
    if not size or len(size)!=2 or min(size)<=0:raise ValueError('Cannot read original texture size for custom routing')
    return fallback if min(size)<limit else main


def build_controls(parent,app,tk,ttk):
    """Normal profile controls; the existing three mode cards choose main."""
    box=ttk.LabelFrame(parent,text='Custom routing — main workflow is selected above')
    box.pack(fill='x',padx=10,pady=(2,8))
    app.size_routing_enabled_var=tk.BooleanVar(value=bool(app.cfg.get('size_routing_enabled',False)))
    app.size_routing_threshold_var=tk.StringVar(value=str(app.cfg.get('size_routing_threshold',64)))
    app.size_routing_fallback_var=tk.StringVar(value=app.cfg.get('size_routing_fallback','Strong Believer'))
    row=ttk.Frame(box);row.pack(fill='x',padx=8,pady=6)
    ttk.Checkbutton(row,text='Route by original size',variable=app.size_routing_enabled_var).pack(side='left',padx=(0,12))
    ttk.Label(row,text='If shortest side is less than').pack(side='left')
    limit=ttk.Spinbox(row,from_=1,to=4096,textvariable=app.size_routing_threshold_var,width=6)
    limit.pack(side='left',padx=5)
    ttk.Label(row,text='px → workflow').pack(side='left',padx=5)
    fallback=ttk.Combobox(row,textvariable=app.size_routing_fallback_var,values=MODES,state='readonly',width=19)
    fallback.pack(side='left')
    def refresh(*_):
        limit.configure(state='normal' if app.size_routing_enabled_var.get() else 'disabled')
        fallback.configure(state='readonly' if app.size_routing_enabled_var.get() else 'disabled')
    app.size_routing_enabled_var.trace_add('write',refresh);refresh()
    def dirty(*_):
        if getattr(app,'_loading_profile',False):return
        if hasattr(app,'saved_state_var'):app.saved_state_var.set('Unsaved changes')
    for var in (app.size_routing_enabled_var,app.size_routing_threshold_var,app.size_routing_fallback_var):
        var.trace_add('write',dirty)
    ttk.Label(box,text='Uses the original dump, before upscale. At the threshold: main workflow. Explicit texture overrides take priority.\nOriginal alpha is restored in every workflow; size routing does not remove effects or small-texture guards.').pack(anchor='w',padx=8,pady=(0,6))


def collect(app,cfg):
    for key in ('enabled','threshold','fallback'):
        var=getattr(app,'size_routing_'+key+'_var',None)
        if var is not None:cfg['size_routing_'+key]=var.get()
    enabled,limit,_=settings(cfg)
    if enabled:cfg['size_routing_threshold']=limit
    return cfg


def load(app,cfg):
    for key,default in (('enabled',False),('threshold',64),('fallback','Strong Believer')):
        var=getattr(app,'size_routing_'+key+'_var',None)
        if var is not None:var.set(cfg.get('size_routing_'+key,default))
