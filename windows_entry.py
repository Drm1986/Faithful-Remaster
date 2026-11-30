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
            'app_icon_loaded':app._app_icon_photo is not None,'gui_constructed':True}
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2),encoding='utf-8')
    for callback in app.tk.call('after','info'):
        app.after_cancel(callback)
    app.destroy()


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
