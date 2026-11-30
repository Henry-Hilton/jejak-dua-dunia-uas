import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
for path in ['/Game/UAS/Maps/Gallery','/Game/Jejak/Maps/Map_Game_1','/Game/Jejak/Maps/Map_Game_2']:
 L.load_level(path)
 for a in list(A.get_all_level_actors()):
  if isinstance(a,u.RecastNavMesh):
   a.modify();a.set_editor_property('force_rebuild_on_load',True);a.set_editor_property('runtime_generation',u.RuntimeGenerationType.DYNAMIC);a.set_editor_property('is_world_partitioned',False)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 u.SystemLibrary.execute_console_command(world,'RebuildNavigation')
 L.save_all_dirty_levels();u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('UAS_NAVIGATION_UPDATED')
