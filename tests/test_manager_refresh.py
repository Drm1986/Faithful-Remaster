"""Real Tk regressions for list identity, viewport and asynchronous refresh."""
import os
from pathlib import Path
import queue
import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import MagicMock,patch
from PIL import Image

os.environ['APPDATA']=str(Path('validation/local-only/core-test-runtime').resolve())
import faithful_remaster as fr


class ManagerHarness(tk.Tk):
    pass


for name in ('_manager_apply_filter','_manager_capture_list_state','_manager_restore_list_state',
             '_manager_selected_paths','_manager_schedule_filter','_manager_refresh_async',
             '_manager_run_pending_refresh','_manager_poll_async','_manager_finish_scan',
             '_manager_load_preview_async','_manager_dispatch_preview','_manager_finish_preview',
             '_manager_clear_preview'):
    setattr(ManagerHarness,name,getattr(fr.V11App,name))


class ManagerRefreshTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir='tests/.tmp');self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()
        self.dump,self.load,self.profile=(self.root/x for x in ('dump','load','profile'))
        for path in (self.dump,self.load,self.profile):path.mkdir()
        self.app=a=ManagerHarness();a.title('Texture Manager refresh test');a.geometry('540x340')
        a.cfg={'manager_sort_by':'name_az','manager_group_by':'none'}
        a.current_profile_name='Fixture'
        a._manager_context=MagicMock(return_value=(a.cfg,self.dump,self.load,self.profile))
        a._manager_on_select=MagicMock();a._manager_render_previews=MagicMock()
        a._manager_start_async_poll=MagicMock()
        a._manager_update_unnecessary_warning=MagicMock();a.log=MagicMock()
        a.manager_list=tk.Listbox(a,selectmode='extended',exportselection=False)
        a.manager_list.pack(fill='both',expand=True)
        a.manager_search_var=tk.StringVar(master=a)
        a.manager_count_var=tk.StringVar(master=a)
        a.manager_info_var=tk.StringVar(master=a,value='Texture')
        a.manager_preset_status_var=tk.StringVar(master=a)
        a.manager_scan_badge_var=tk.StringVar(master=a)
        a.manager_scan_badge=tk.Label(a)
        a.manager_filter_vars={};a.manager_all_files=[];a.manager_visible_entries=[]
        a.manager_quarantined_files=[];a.manager_orphaned_outputs=[];a.manager_quarantine_metadata={}
        a.manager_output_status={};a.manager_visual_status={};a.manager_transparency_status={};a.manager_file_stats={}
        a.manager_filter_generation=0;a.manager_scan_generation=0;a.manager_scan_running=False
        a.manager_preview_generation=0;a.manager_preview_jobs=0;a.manager_async_poll_after=None
        a.manager_async_q=queue.Queue();a.manager_dump_pil=a.manager_load_pil=None
        a.manager_dump_canvas=a.manager_load_canvas=None
        for name,value in (('load_exception_patterns',[]),('load_texture_preset_overrides',{})):
            item=patch.object(fr,name,return_value=value);item.start();self.addCleanup(item.stop)
        a.update()
        self.addCleanup(self.finish)

    def finish(self):
        for callback in self.app.tk.call('after','info'):
            self.app.after_cancel(callback)
        self.app.destroy()

    def populate(self,count=1500):
        a=self.app
        a.manager_all_files=[self.dump/f'texture_{index:05}.png' for index in range(count)]
        a.manager_file_stats={str(path):dict(mtime=index,size=100,dimensions=(32,32),pixels=1024)
                              for index,path in enumerate(a.manager_all_files)}
        a._manager_apply_filter();a.update_idletasks()

    def select(self,indices,top=600):
        a=self.app;a.manager_list.selection_clear(0,'end')
        for index in indices:a.manager_list.selection_set(index)
        a.manager_list.activate(indices[-1]);a.manager_list.selection_anchor(indices[0])
        a.manager_list.yview(top);a.update_idletasks()

    def test_status_refresh_preserves_multiselection_active_anchor_and_scroll(self):
        self.populate();self.select([610,612,614])
        a=self.app;before=a._manager_capture_list_state()
        a.manager_output_status[str(a.manager_all_files[610])]=True
        a._manager_apply_filter();a.update_idletasks()
        after=a._manager_capture_list_state()
        for key in ('selected_keys','active_key','anchor_key','top_key','top_offset'):
            self.assertEqual(before[key],after[key],key)

    def test_new_rows_at_front_keep_top_texture_and_latest_user_selection(self):
        self.populate();self.select([610])
        a=self.app
        # User chooses a different row while the background scan is in flight.
        self.select([720,722],top=700);before=a._manager_capture_list_state()
        new=self.dump/'aaa_new_texture.png'
        a.manager_all_files.insert(0,new);a.manager_file_stats[str(new)]=dict(mtime=9999,size=10)
        a._manager_apply_filter();after=a._manager_capture_list_state()
        self.assertEqual(after['selected_keys'],before['selected_keys'])
        self.assertEqual(after['top_key'],before['top_key'])

    def test_unchanged_refresh_never_replaces_the_list_model(self):
        self.populate();self.select([610]);a=self.app
        with patch.object(a.manager_list_rows_var,'set',wraps=a.manager_list_rows_var.set) as setter:
            for _ in range(8):a._manager_apply_filter()
        setter.assert_not_called()
        self.assertEqual(a._manager_selected_paths(),[a.manager_all_files[610]])

    def test_removed_selection_does_not_jump_to_first_texture(self):
        self.populate();self.select([610]);a=self.app
        removed=a.manager_all_files.pop(610)
        a._manager_apply_filter()
        self.assertEqual(a.manager_list.curselection(),())
        self.assertGreater(a.manager_list.nearest(0),500)
        self.assertNotIn(removed,a._manager_selected_paths())

    def test_group_header_viewport_survives_refresh(self):
        self.populate();a=self.app;a.cfg['manager_group_by']='status'
        for path in a.manager_all_files[:600]:a.manager_output_status[str(path)]=True
        a._manager_apply_filter();a.update_idletasks()
        header=a.manager_visible_entries.index(None,1)
        a.manager_list.yview(header);a.manager_list.selection_clear(0,'end')
        a.manager_list.selection_set(header+3);a.update_idletasks()
        before=a._manager_capture_list_state()
        a.manager_output_status[str(a.manager_all_files[-1])]=True
        a._manager_apply_filter();after=a._manager_capture_list_state()
        self.assertEqual(before['top_key'],after['top_key'])
        self.assertEqual(before['top_offset'],after['top_offset'])
        self.assertEqual(before['selected_keys'],after['selected_keys'])

    def test_ten_thousand_rows_commit_atomically_without_insert_callbacks(self):
        a=self.app
        with patch.object(a.manager_list,'insert',side_effect=AssertionError('No per-row insertion')):
            self.populate(10000)
        self.assertEqual(a.manager_list.size(),10000)
        self.select([9000,9002],top=8990)
        a.manager_output_status[str(a.manager_all_files[0])]=True
        a._manager_apply_filter()
        self.assertEqual(a.manager_list.curselection(),(9000,9002))

    def test_repeated_manual_refresh_is_single_flight_and_coalesced(self):
        a=self.app
        with patch.object(fr.threading,'Thread') as thread:
            a._manager_refresh_async(force=True)
            for _ in range(20):a._manager_refresh_async(force=True)
        self.assertEqual(thread.call_count,1)
        self.assertTrue(a.manager_refresh_pending)
        with patch.object(a,'after_idle') as schedule:
            a._manager_run_pending_refresh();a._manager_run_pending_refresh()
        self.assertEqual(schedule.call_count,1)

    def test_profile_switch_cancels_old_scan_and_drops_its_results(self):
        a=self.app;self.populate(20)
        with patch.object(fr.threading,'Thread'):
            a._manager_refresh_async()
            a.current_profile_name='Different'
            a._manager_refresh_async(force=True)
        self.assertTrue(a.manager_scan_cancel.is_set())
        self.assertEqual(a.manager_visible_entries,[])
        before=list(a.manager_all_files)
        with patch.object(a,'_manager_run_pending_refresh'):
            a._manager_finish_scan(a.manager_scan_generation,[],[],[],{},{},{},{},{})
        self.assertEqual(before,a.manager_all_files)

    def test_preview_decoder_keeps_only_latest_pending_selection(self):
        a=self.app;paths=[]
        for index in range(3):
            path=self.dump/f'preview_{index}.png';Image.new('RGB',(8+index,8),(index*40,0,0)).save(path);paths.append(path)
        jobs=[]
        def thread(**kwargs):jobs.append(kwargs['target']);return MagicMock()
        with patch.object(fr.threading,'Thread',side_effect=thread):
            for path in paths:a._manager_load_preview_async(path,path)
            self.assertEqual(len(jobs),1)
            jobs[0]();a._manager_poll_async()
            self.assertEqual(len(jobs),2)
            self.assertIsNone(a.manager_dump_pil)
            jobs[1]();a._manager_poll_async()
        self.assertEqual(a.manager_dump_pil.size,(10,8))
        self.assertEqual(a.manager_preview_jobs,0)

    def test_same_preview_is_not_decoded_again_but_changed_output_is(self):
        a=self.app;path=self.dump/'preview.png';Image.new('RGB',(8,8),'red').save(path)
        jobs=[]
        def thread(**kwargs):jobs.append(kwargs['target']);return MagicMock()
        with patch.object(fr.threading,'Thread',side_effect=thread):
            a._manager_load_preview_async(path,path);jobs[0]();a._manager_poll_async()
            a._manager_load_preview_async(path,path)
            self.assertEqual(len(jobs),1)
            Image.new('RGB',(16,16),'blue').save(path)
            a._manager_load_preview_async(path,path)
            self.assertEqual(len(jobs),2)

    def test_clearing_view_invalidates_inflight_preview(self):
        a=self.app;path=self.dump/'preview.png';Image.new('RGB',(8,8),'red').save(path)
        jobs=[]
        with patch.object(fr.threading,'Thread',side_effect=lambda **kw:(jobs.append(kw['target']) or MagicMock())):
            a._manager_load_preview_async(path,path)
            a._manager_clear_preview('No matching textures')
            jobs[0]();a._manager_poll_async()
        self.assertIsNone(a.manager_dump_pil)
        self.assertEqual(a.manager_info_var.get(),'No matching textures')

    def test_search_typing_is_debounced(self):
        a=self.app
        for _ in range(12):a._manager_schedule_filter()
        callbacks=a.tk.call('after','info')
        self.assertEqual(len(callbacks),1)

    def test_horizontal_viewport_is_preserved(self):
        self.populate();a=self.app
        path=self.dump/('long_texture_name_'*15+'.png')
        a.manager_all_files.append(path)
        a.manager_file_stats[str(path)]=dict(mtime=1,size=1,dimensions=(32,32))
        a._manager_apply_filter();a.update_idletasks()
        self.select([610]);a.manager_list.xview_moveto(0.4);a.update_idletasks()
        before=a.manager_list.xview()[0]
        self.assertGreater(before,0)
        a.manager_output_status[str(a.manager_all_files[610])]=True
        a._manager_apply_filter()
        self.assertAlmostEqual(a.manager_list.xview()[0],before,places=3)

    def test_debounced_search_actually_applies_without_delayed_old_rebuild(self):
        self.populate(100);a=self.app
        a.manager_search_var.set('texture_00009.png')
        a._manager_schedule_filter()
        deadline=time.monotonic()+1
        while a.manager_list.size()!=1 and time.monotonic()<deadline:
            a.update();time.sleep(0.005)
        self.assertEqual(a.manager_list.size(),1)
        self.assertIsNone(a.manager_filter_after)
