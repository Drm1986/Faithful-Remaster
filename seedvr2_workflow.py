"""Native SeedVR2 workflow shared by standalone tests and edge-protected graphs."""
def build_graph(seed=42, scale=4):
    return {
        '1': {'class_type':'LoadImage','inputs':{'image':'original_dump.png'}},
        '2': {'class_type':'ImageScaleBy','inputs':{'image':['1',0],'upscale_method':'lanczos','scale_by':scale}},
        '3': {'class_type':'SeedVR2Preprocess','inputs':{'resized_images':['2',0]}},
        '4': {'class_type':'SaveImage','inputs':{'images':['11',0],'filename_prefix':'faithful_seedvr2_test'}},
        '5': {'class_type':'VAEEncodeTiled','inputs':{'pixels':['3',0],'vae':['8',0],
            'tile_size':512,'overlap':128,'temporal_size':4096,'temporal_overlap':8}},
        '6': {'class_type':'KSampler','inputs':{'model':['7',0],'positive':['9',0],'negative':['9',1],
            'latent_image':['5',0],'seed':seed,'steps':1,'cfg':1.0,'sampler_name':'euler','scheduler':'simple','denoise':1.0}},
        '7': {'class_type':'UNETLoader','inputs':{'unet_name':'seedvr2_3b_int8_convrot.safetensors','weight_dtype':'default'}},
        '8': {'class_type':'VAELoader','inputs':{'vae_name':'seedvr2_ema_vae_fp16.safetensors'}},
        '9': {'class_type':'SeedVR2Conditioning','inputs':{'model':['7',0],'vae_conditioning':['5',0]}},
        '10': {'class_type':'VAEDecodeTiled','inputs':{'samples':['6',0],'vae':['8',0],
            'tile_size':512,'overlap':128,'temporal_size':4096,'temporal_overlap':8}},
        '11': {'class_type':'SeedVR2PostProcessing','inputs':{'images':['10',0],
            'original_resized_images':['2',0],'color_correction_method':'none'}},
    }

