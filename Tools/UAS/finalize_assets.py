import unreal as u,json,os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);out={}
for name in ['Gallery','Forest','Ruins']:
 L.load_level('/Game/UAS/Maps/'+name)
 for a in A.get_all_level_actors():
  if isinstance(a,u.RecastNavMesh):a.modify();a.set_editor_property('force_rebuild_on_load',False);a.set_editor_property('runtime_generation',u.RuntimeGenerationType.DYNAMIC)
  if isinstance(a,u.JejakExhibit) and a.get_class().get_name().startswith('BP_Portal') and name=='Gallery':a.modify();a.set_editor_property('destination','Forest')
  if isinstance(a,u.AmbientSound) and name=='Gallery':a.modify();a.audio_component.set_editor_property('auto_activate',True)
 L.save_all_dirty_levels();u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
 actors=A.get_all_level_actors()
 data={'actors':len(actors),'exhibits':[],'particles':[],'audio':[],'foliage_instances':0,'game_mode':str(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_world_settings().get_editor_property('default_game_mode'))}
 for a in actors:
  if isinstance(a,u.JejakExhibit):data['exhibits'].append({'class':a.get_class().get_name(),'title':a.get_editor_property('exhibit_title'),'destination':str(a.get_editor_property('destination'))})
  for c in a.get_components_by_class(u.HierarchicalInstancedStaticMeshComponent):data['foliage_instances']+=c.get_instance_count()
  for c in a.get_components_by_class(u.ParticleSystemComponent):
   if c.template:data['particles'].append(str(c.template.get_path_name()))
  for c in a.get_components_by_class(u.AudioComponent):
   if c.sound:data['audio'].append({'sound':c.sound.get_path_name(),'spatial':c.get_editor_property('allow_spatialization'),'attenuation':str(c.get_editor_property('attenuation_settings'))})
 assert len(data['exhibits'])>=3 and len(set(data['particles']))>=3 and data['foliage_instances']>0
 out[name]=data
out['blueprints']={}
for folder in ['/Game/UAS/Blueprints','/Game/Jejak/Blueprints','/Game/XRFramework/Blueprints']:
 for path in E.list_assets(folder,recursive=True,include_folder=False):
  asset=E.load_asset(path)
  if isinstance(asset,u.Blueprint):out['blueprints'][str(path)]={'compiled':u.BlueprintEditorLibrary.compile_blueprint(asset),'graphs':[g.get_name() for g in u.BlueprintEditorLibrary.list_graphs(asset)]}
assert all(v['compiled'] for v in out['blueprints'].values())
with open(os.path.join(ROOT,'output/UAS/asset_verification.json'),'w') as f:json.dump(out,f,indent=2)
u.log('UAS_ASSET_VERIFICATION_PASSED')
