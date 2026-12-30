"""In UE 5.9, Execute Python Script in the open K editor map. No actors saved."""
from pathlib import Path
import unreal as u
import json,time,math
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
shots=json.loads((root/'ToolsDawnK/views.json').read_text())
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=editor.get_editor_world().get_path_name().split('.')[0]
if level!='/Game/MoonPort/DawnK/Maps/L_FirstLight_DawnK':raise RuntimeError('Open Dawn K first')
out=root/'Saved'/'GardenReview'/time.strftime('%Y%m%d-%H%M%S')
out.mkdir(parents=True)
def point(v):return u.Vector(v[0]*100,-v[1]*100,v[2]*100)
class Review:
    def __init__(self):
        self.queue=list(shots)
        self.camera=None
        self.task=None
        self.handle=u.register_slate_post_tick_callback(self.tick)
    def tick(self,dt):
        try:
            if editor.get_editor_world().get_path_name().split('.')[0]!=level:raise RuntimeError('Map switched')
            if self.task:
                if not self.task.is_task_done():
                    if time.monotonic()>self.limit:raise RuntimeError('Capture timeout')
                    return
                if not self.path.is_file() or self.path.stat().st_size<2048:raise RuntimeError(str(self.path))
                self.task=None
                u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(self.camera)
                self.camera=None
            if not self.queue:
                u.unregister_slate_post_tick_callback(self.handle)
                u.log('Dawn K rendered '+str(out))
                return
            key=self.queue.pop(0)
            eye,target,lens=shots[key]
            rot=u.MathLibrary.find_look_at_rotation(point(eye),point(target))
            self.camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,point(eye),rot,transient=True)
            self.camera.get_component_by_class(u.CameraComponent).set_field_of_view(math.degrees(2*math.atan(18/lens)))
            self.path=out/('DawnK_UE59_Editor_'+key+'.png')
            self.limit=time.monotonic()+180
            self.task=u.AutomationLibrary.take_high_res_screenshot(2560,1440,str(self.path),camera=self.camera,delay=3.0)
            if not self.task:raise RuntimeError('No screenshot task')
        except Exception:
            u.unregister_slate_post_tick_callback(self.handle)
            if self.camera:u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(self.camera)
            raise
review=Review()
