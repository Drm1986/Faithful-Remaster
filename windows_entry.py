"""Standalone Windows entry point; includes an isolated release startup check."""
import json
import os
from pathlib import Path
import sys
import traceback


def main():
    import faithful_remaster as fr
    app=fr.V11App()
    if '--smoke-test' not in sys.argv:
        app.mainloop()
        return
    destination=Path(sys.argv[sys.argv.index('--smoke-test')+1])
    app.withdraw()
    app.update_idletasks()
    import PIL._imaging
    import _tkinter
    import separate_alpha_workflow
    import material_comparison
    import seedvr2_zero_noise
    import ssl
    tls_context=ssl.create_default_context()
    from strong_believer_detail import build_graph
    # Exercise data paths used by modules, not only the main application.
    assert separate_alpha_workflow.ALPHA_PATH.is_file()
    seedvr2_zero_noise.build_graph()
    # Loading the baseline catches missing package data used by detail recovery.
    assert (fr.APP_DIR/'workflows/baselines/Strong_Believer_11.10.87_API.json').is_file()
    profiles=[]
    for name in fr.BUILTIN_WORKFLOW_PROFILE_NAMES:
        profile=fr.find_workflow_profile_exact(name)
        fr.validate_comfy_api_workflow(profile['api_path'],profile['load_node'],profile['save_node'])
        profiles.append(profile['name'])
    report={'version':fr.APP_VERSION,'frozen':bool(getattr(sys,'frozen',False)),
            'executable':sys.executable,'app_dir':str(fr.APP_DIR),'profiles':profiles,
            'pillow_extension':PIL._imaging.__file__,'tk_extension':_tkinter.__file__,
            'native_icon_applied':fr.apply_native_windows_icon(app,app._app_icon_ico),
            'header_icon_loaded':app._header_logo_photo is not None,
            'app_icon_loaded':app._app_icon_photo is not None,'gui_constructed':True,
            'ssl_context_created':True}
    report['tls_verification_required']=tls_context.verify_mode==ssl.CERT_REQUIRED and tls_context.check_hostname
    diagnostic_url=os.environ.get('FAITHFUL_SMOKE_COMFY_URL')
    if diagnostic_url:
        report['backend_status']=fr.check_comfy_status(diagnostic_url)
        try:
            report['backend_system_stats']=fr.get_json(diagnostic_url.rstrip('/')+'/system_stats')
            if os.environ.get('FAITHFUL_SMOKE_COMFY_ROUNDTRIP')=='1':
                from PIL import Image
                source=destination.parent/'network-test-source.png'
                Image.new('RGB',(32,32),(30,140,90)).save(source)
                graph={'1':{'class_type':'LoadImage','inputs':{'image':'input.png'}},
                       '2':{'class_type':'ImageScaleBy','inputs':{'image':['1',0],'scale_by':4,'upscale_method':'lanczos'}},
                       '4':{'class_type':'SaveImage','inputs':{'images':['2',0],'filename_prefix':'faithful_packaging_network_test'}}}
                result=fr.run_comfy_image_workflow_to_file(diagnostic_url,graph,source,'1','4',
                    'faithful_packaging_network_test',120)
                fr.validate_image_file(result,(128,128))
                report['comfy_upload_prompt_poll_download_passed']=True
                Path(result).unlink(missing_ok=True)
        except Exception:
            report['backend_traceback']=traceback.format_exc()
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2),encoding='utf-8')
    for callback in app.tk.call('after','info'):
        app.after_cancel(callback)
    app.destroy()
    if diagnostic_url and (not report['backend_status']['online'] or 'backend_traceback' in report):
        raise RuntimeError('Frozen backend check failed; inspect '+str(destination))


if __name__=='__main__':
    try:
        main()
    except BaseException:
        detail=traceback.format_exc()
        folder=Path(os.environ.get('APPDATA',Path.home()))/'Faithful Remaster'/'logs'
        folder.mkdir(parents=True,exist_ok=True)
        path=folder/'startup-error.txt';path.write_text(detail,encoding='utf-8')
        if '--smoke-test' not in sys.argv:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,'Faithful Remaster could not start.\nDetails: '+str(path),'Faithful Remaster',0x10)
        raise SystemExit(1)
