import unreal as u,json,os
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);out={}
for path in ['/Game/UAS/Maps/Gallery','/Game/Jejak/Maps/Map_Game_1','/Game/Jejak/Maps/Map_Game_2']:
 L.load_level(path);items=[]
 for a in A.get_all_level_actors():
  if isinstance(a,(u.NavMeshBoundsVolume,u.RecastNavMesh,u.PlayerStart)):
   d={'class':a.get_class().get_name(),'bounds':str(a.get_actor_bounds(False))}
   for n in ['runtime_generation','is_world_partitioned','can_be_main_nav_data','force_rebuild_on_load','is_spatially_loaded','is_editor_only_actor','is_world_partitioned_navmesh']:
    try:d[n]=str(a.get_editor_property(n))
    except Exception:pass
   items.append(d)
 out[path]=items
print(json.dumps(out,indent=2))
