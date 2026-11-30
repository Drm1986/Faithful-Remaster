import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr
import faithful_universal as universal
import workflow_memory
import test_core_pipeline as pipeline


class SRFailureTests(unittest.TestCase):
    def test_history_error_is_rejected_even_if_an_output_is_present(self):
        entry=dict(status=dict(status_str='error',completed=True,messages=[['execution_error',
            dict(node_id='15:26',exception_message='Unable to allocate 1.00 GiB')]]),
            outputs={'4':{'images':[{'filename':'partial.png'}]}})
        with patch.object(fr,'get_json',return_value={'failed':entry}):
            with self.assertRaisesRegex(fr.ComfyAPIError,'Unable to allocate'):
                fr.find_output('http://127.0.0.1:8188','failed',1,save_node_id='4')

    def test_large_processed_input_is_rejected_before_upload(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as d:
            image=Path(d)/'processed.png';Image.new('RGB',(2048,2048),(80,100,30)).save(image)
            graph=json.loads(Path('workflows/Faithful_RGB_Workflow_API_Clean_Heart.json').read_text())
            with patch.object(fr,'upload_to_comfy',side_effect=AssertionError('Do not upload an unsafe graph')):
                with self.assertRaisesRegex(ValueError,'8192x8192'):
                    fr.run_comfy_image_workflow_to_file('http://127.0.0.1:8188',graph,image,'1','4','test')
            Image.new('RGB',(32,32)).save(image)
            workflow_memory.validate_direct_sr_shader(graph,'1',image)

    def test_optional_sr_failure_does_not_resize_or_modify_base(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as d:
            image=Path(d)/'base.png';Image.new('RGB',(128,128),(80,100,30)).save(image);before=image.read_bytes()
            def fail(*_):raise MemoryError('GLSL allocation failed')
            with self.assertRaisesRegex(RuntimeError,'resize-only replacement refused'):
                fr.perform_optional_detail_super_resolution(image,(32,32),'2K','Clean Heart',{},run_sr=fail)
            self.assertEqual(image.read_bytes(),before)

    def test_sr_budget_refusal_is_not_reported_as_success(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as d:
            image=Path(d)/'base.png';Image.new('RGB',(512,512),(80,100,30)).save(image);before=image.read_bytes()
            with self.assertRaisesRegex(RuntimeError,'above budget'):
                fr.perform_optional_detail_super_resolution(image,(128,128),'2K','Clean Heart',
                    {'max_ai_super_resolution_pixels':1048576},run_sr=lambda *_:self.fail('No model should run'))
            self.assertEqual(image.read_bytes(),before)

    def test_native_success_and_protected_resize_remain_available(self):
        Path('tests/.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='tests/.tmp') as d:
            image=Path(d)/'base.png';Image.new('RGB',(128,128),(80,100,30)).save(image);before=image.read_bytes()
            result=fr.perform_optional_detail_super_resolution(image,(32,32),'Workflow native (4x)','Clean Heart',{},
                run_sr=lambda *_:self.fail('Native should not invoke extra SR'))
            self.assertEqual(result['size'],(128,128));self.assertEqual(image.read_bytes(),before)
            result=fr.perform_optional_detail_super_resolution(image,(32,32),'2K','Clean Heart',{},run_sr=None)
            self.assertFalse(result['ai_detail_pass']);self.assertEqual(result['size'],(2048,2048))

    def test_base_shader_error_cannot_save_a_resize_or_replace_previous_output(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        Image.new('RGB',(32,32),(80,100,30)).save(case.source)
        Image.new('RGB',(128,128),(90,110,40)).save(case.output);before=case.output.read_bytes()
        case.cfg.update(overwrite=True,ignore_existing_silently=False,target_output_resolution='2K')
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=fr.ComfyAPIError('GLSL out of memory')), \
             patch.object(fr,'perform_optional_detail_super_resolution',side_effect=AssertionError('Failed base cannot become resize')):
            with self.assertRaisesRegex(fr.ComfyAPIError,'GLSL out of memory'):case.worker().process_one(case.source)
        self.assertEqual(case.output.read_bytes(),before)

    def test_extra_sr_error_preserves_previous_game_output(self):
        case=pipeline.CoreTests();case.setUp();self.addCleanup(case.doCleanups)
        Image.new('RGB',(32,32),(80,100,30)).save(case.source)
        Image.new('RGB',(128,128),(90,110,40)).save(case.output);before=case.output.read_bytes()
        case.cfg.update(overwrite=True,ignore_existing_silently=False,target_output_resolution='2K')
        def base(*args,**kwargs):
            path=case.root/'native.png';Image.new('RGB',(128,128),(90,110,40)).save(path);return path
        with patch.object(universal,'run_backend_workflow_to_file',side_effect=base), \
             patch.object(fr,'run_comfy_image_workflow_to_file',side_effect=fr.ComfyAPIError('Extra SR unavailable')):
            with self.assertRaisesRegex(RuntimeError,'resize-only replacement refused'):case.worker().process_one(case.source)
        self.assertEqual(case.output.read_bytes(),before)
