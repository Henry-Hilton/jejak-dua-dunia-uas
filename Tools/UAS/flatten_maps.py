"""The small UAS spaces do not need World Partition; copy authored actors into ordinary maps."""
import unreal as u
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);AT=u.AssetToolsHelpers.get_asset_tools()
for name,new_name in [('Map_Game_1','Forest'),('Map_Game_2','Ruins')]:
 L.load_level('/Game/Jejak/Maps/'+name)
 actors=[a for a in A.get_all_level_actors() if not isinstance(a,(u.LandscapeProxy,u.NavMeshBoundsVolume,u.RecastNavMesh)) and not any(n in a.get_class().get_name() for n in ['WorldDataLayers','WorldPartition'])]
 path='/Game/UAS/Maps/'+new_name
 A.set_selected_level_actors(actors)
 scene=u.JejakAuthoring.copy_selected_scene()
 if len(scene)<100:raise RuntimeError('Scene export is empty')
 if not L.new_level(path):raise RuntimeError('Cannot create destination '+path)
 u.JejakAuthoring.paste_scene(scene)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 u.log('COPIED_ACTORS '+str(len(A.get_all_level_actors())))
 world.get_world_settings().set_editor_property('default_game_mode',u.JejakGameMode)
 E.save_loaded_asset(world,only_if_is_dirty=False)
 L.load_level(path)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 ground=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,-35));ground.set_actor_label('UAS_TerrainBase');ground.set_actor_scale3d(u.Vector(80,80,.4));ground.static_mesh_component.set_static_mesh(E.load_asset('/Engine/BasicShapes/Cube'));ground.static_mesh_component.set_material(0,E.load_asset('/Game/Jejak/Art/'+('M_Moss' if name.endswith('1') else 'M_Sand')))
 for a in A.get_all_level_actors():
  if isinstance(a,u.PlayerStart):a.modify();a.set_actor_location(u.Vector(-850,0,110),False,False)
  if isinstance(a,u.JejakExhibit) and a.get_class().get_name().startswith('BP_Portal'):a.modify();a.set_editor_property('destination','Ruins' if new_name=='Forest' else 'Gallery')
 u.SystemLibrary.execute_console_command(world,'BRUSH ADDVOLUME CLASS=/Script/NavigationSystem.NavMeshBoundsVolume')
 for nav in [a for a in A.get_all_level_actors() if isinstance(a,u.NavMeshBoundsVolume)]:
  nav.modify();nav.set_actor_location(u.Vector(0,0,150),False,False)
  _,ext=nav.get_actor_bounds(False);nav.set_actor_scale3d(u.Vector(3800/max(ext.x,1),3200/max(ext.y,1),650/max(ext.z,1)))
 u.SystemLibrary.execute_console_command(world,'RebuildNavigation');L.save_all_dirty_levels();u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
u.log('UAS_ORDINARY_MAPS_COMPLETE')
u.SystemLibrary.quit_editor()
