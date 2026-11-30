"""Add the UAS museum to the existing UTS worlds. Run once against a backup."""
import unreal as u, os, json, math
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
E=u.EditorAssetLibrary;AT=u.AssetToolsHelpers.get_asset_tools();A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
for d in ['Maps','Blueprints','Particles','Audio','Input','Art']:E.make_directory('/Game/UAS/'+d)
u.JejakAuthoring.build_blueprints();u.JejakAuthoring.build_particles();u.JejakAuthoring.build_inputs_and_cues()

def mat(name,color,emissive=.10):
 path='/Game/UAS/Art/'+name
 if E.does_asset_exist(path):return E.load_asset(path)
 m=AT.create_asset(name,'/Game/UAS/Art',u.Material,u.MaterialFactoryNew())
 for prop,value in [(u.MaterialProperty.MP_BASE_COLOR,color),(u.MaterialProperty.MP_EMISSIVE_COLOR,tuple(x*emissive for x in color))]:
  n=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant3Vector);n.set_editor_property('constant',u.LinearColor(*value,1));u.MaterialEditingLibrary.connect_material_property(n,'',prop)
 n=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant);n.set_editor_property('r',.85);u.MaterialEditingLibrary.connect_material_property(n,'',u.MaterialProperty.MP_ROUGHNESS)
 m.set_editor_property('used_with_instanced_static_meshes',True);u.MaterialEditingLibrary.recompile_material(m);E.save_loaded_asset(m);return m
M={n:mat(n,c) for n,c in {'M_Stone':(.30,.36,.38),'M_Teal':(.04,.35,.29),'M_Brass':(.66,.37,.11),'M_White':(.82,.78,.65),'M_Charcoal':(.025,.045,.06),'M_Green':(.11,.34,.17),'M_Wood':(.17,.075,.025),'M_Blue':(.04,.13,.23)}.items()}
Meshes={n:E.load_asset('/Engine/BasicShapes/'+n) for n in ['Cube','Cylinder','Sphere','Cone']}
def shape(label,kind,pos,scale,material='M_Stone',rot=0):
 a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(yaw=rot));a.tags=['UASGenerated'];a.set_actor_label(label);a.set_actor_scale3d(u.Vector(*scale));a.static_mesh_component.set_static_mesh(Meshes[kind]);a.static_mesh_component.set_material(0,M[material]);a.static_mesh_component.set_collision_profile_name('BlockAll');return a
def text(label,body,pos,size=22,yaw=180):
 a=A.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(yaw=yaw));a.tags=['UASGenerated'];a.set_actor_label(label);c=a.get_component_by_class(u.TextRenderComponent);c.set_text(body);c.set_world_size(size);c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);c.set_text_render_color(u.Color(225,240,225,255));return a

# Real SoundCue assets. Each cue owns one looping Wave Player, not a new playback per click.
Cues={}
for source in ['Forest_Music','Forest_Ambience','Desert_Music','Desert_Ambience']:
 path='/Game/UAS/Audio/SC_'+source
 Cues[source]=E.load_asset(path)
atten=E.load_asset('/Game/UAS/Audio/SA_Exhibit') if E.does_asset_exist('/Game/UAS/Audio/SA_Exhibit') else AT.create_asset('SA_Exhibit','/Game/UAS/Audio',u.SoundAttenuation,u.SoundAttenuationFactory())
settings=atten.get_editor_property('attenuation');settings.set_editor_property('attenuate',True);settings.set_editor_property('spatialize',True);settings.set_editor_property('attenuation_shape_extents',u.Vector(100,0,0));settings.set_editor_property('falloff_distance',1100);atten.set_editor_property('attenuation',settings);E.save_loaded_asset(atten)

# Right trigger mappings supplement, rather than replace, the XR template's grip/teleport contexts.
action=E.load_asset('/Game/UAS/Input/IA_Select') if E.does_asset_exist('/Game/UAS/Input/IA_Select') else AT.create_asset('IA_Select','/Game/UAS/Input',u.InputAction,u.InputAction_Factory())
action.set_editor_property('value_type',u.InputActionValueType.BOOLEAN);E.save_loaded_asset(action)
context=E.load_asset('/Game/UAS/Input/IMC_Museum') if E.does_asset_exist('/Game/UAS/Input/IMC_Museum') else AT.create_asset('IMC_Museum','/Game/UAS/Input',u.InputMappingContext,u.InputMappingContext_Factory())

Info={
 0:('GALERI ASAL','Dua diorama fiksi memperkenalkan hubungan bentuk, material dan suasana. Hutan memakai vegetasi dan air; reruntuhan memakai kolom dan batu pasir. Ini interpretasi desain, bukan artefak sejarah asli.'),
 1:('HUTAN EMBUN','Tajuk dan batang menggunakan hierarchical instancing. Kolam adalah mesh dekoratif. Dengarkan ambience spasial dari pedestal ini dan bandingkan volume saat berjalan menjauh. Seluruh lanskap adalah karya fiksi.'),
 2:('RERUNTUHAN SENJA','Kolom dan balok membentuk irama ruang dengan material batu pasir hangat. Kaktus membedakan vegetasi dari hutan. Monumen matahari adalah bentuk simbolis fiksi; tidak merepresentasikan situs sejarah tertentu.')}
paths=['/Game/UAS/Maps/Gallery','/Game/Jejak/Maps/Map_Game_1','/Game/Jejak/Maps/Map_Game_2']
def exhibit(kind,title,body,pos,index,destination='Gallery',sound=None):
 a=A.spawn_actor_from_class(E.load_blueprint_class('/Game/UAS/Blueprints/BP_'+kind+'Exhibit'),u.Vector(*pos));a.tags=['UASGenerated'];a.set_actor_label(kind+'_'+title)
 a.set_editor_property('exhibit_title',title);a.set_editor_property('description',body);a.set_editor_property('destination',destination)
 a.mesh.set_static_mesh(Meshes['Cylinder']);a.mesh.set_world_scale3d(u.Vector(1.25,1.25,1));a.mesh.set_material(0,M['M_Charcoal'])
 a.label.set_relative_location(u.Vector(-54,0,86),False,False);a.label.set_world_size(15)
 a.effect.set_template(E.load_asset('/Game/UAS/Particles/'+['PS_Fireflies','PS_WaterMist','PS_GoldDust'][index%3]))
 if sound:a.spatial_sound.set_sound(Cues[sound]);a.spatial_sound.set_editor_property('attenuation_settings',atten);a.spatial_sound.set_editor_property('allow_spatialization',True);a.spatial_sound.set_volume_multiplier(.65)
 return a

for i,path in enumerate(paths):
 if i==0:
  if E.does_asset_exist(path):L.load_level(path)
  else:L.new_level_from_template(path,'/Engine/Maps/Templates/Template_Default')
  for old in list(A.get_all_level_actors()):
   if old.actor_has_tag('UASGenerated'):A.destroy_actor(old)
  # A tailored indoor gallery, not a template room.
  for a in list(A.get_all_level_actors()):
   if isinstance(a,u.StaticMeshActor):A.destroy_actor(a)
  shape('GalleryFloor','Cube',(100,0,-15),(26,22,.3),'M_Stone')
  for p,s in [((100,1100,220),(26,.18,4.4)),((100,-1100,220),(26,.18,4.4)),((1400,0,220),(.18,22,4.4)),((-1200,0,220),(.18,22,4.4))]:shape('GalleryWall','Cube',p,s,'M_Charcoal')
  shape('GalleryRunner','Cube',(0,0,3),(22,3,.04),'M_Teal')
  for j in range(8):
   shape('GalleryFin','Cube',(-1000+j*320,1080,230),(.18,.35,4.6),'M_Brass')
  for y in [-620,620]:shape('DioramaTable','Cube',(500,y,45),(6,5,.9),'M_Charcoal')
  shape('ForestDiorama','Cube',(500,-620,100),(5,4,.2),'M_Green')
  for j in range(12):
   x=310+(j%4)*120;y=-770+(j//4)*130
   shape('MiniTreeTrunk','Cylinder',(x,y,145),(.18,.18,.8),'M_Wood');shape('MiniTreeCanopy','Sphere',(x,y,190),(.8,.8,1),'M_Green')
  for j in range(6):shape('MiniColumn','Cylinder',(330+j*65,620,160),(.3,.3,1.2),'M_White')
  shape('MiniLintel','Cube',(500,620,227),(4,.5,.25),'M_Brass')
  for j in range(3):
   bp=A.spawn_actor_from_class(E.load_blueprint_class('/Game/XRFramework/Blueprints/BP_Grabbable_SmallCube'),u.Vector(900,-150+j*150,150));bp.tags=['Artifact','UASGenerated']
   shape('ReplicaStand','Cylinder',(900,-150+j*150,55),(1.1,1.1,1.1),'M_White')
  # Foliage in the gallery is part of the forest diorama, in addition to its static exhibits.
  foliage=A.spawn_actor_from_class(E.load_blueprint_class('/Game/Jejak/Blueprints/BP_ForestCanopy'),u.Vector())
  foliage.tags=['UASGenerated']
  comp=foliage.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
  for j in range(8):comp.add_instance(u.Transform(location=u.Vector(350+(j%4)*100,-780+(j//4)*150,210),scale=u.Vector(.65,.65,.9)),False)
 else:
  L.load_level(path)
  for old in list(A.get_all_level_actors()):
   if old.actor_has_tag('UASGenerated') or old.get_actor_label() in ['WelcomeBoard','Instructions','MapSelectionHint','MapTitle']:A.destroy_actor(old)
 for a in list(A.get_all_level_actors()):
  a.modify()
  if isinstance(a,u.PlayerStart):a.set_actor_location(u.Vector(-850,0,110),False,False);a.set_actor_rotation(u.Rotator(yaw=0),False)
  if a.get_class().get_name().startswith('BP_Grabbable'):a.tags=list(set(list(a.tags)+[u.Name('Artifact')]))
  if isinstance(a,u.DirectionalLight):a.light_component.set_editor_property('mobility',u.ComponentMobility.MOVABLE);a.light_component.set_intensity(4);a.set_actor_rotation(u.Rotator(pitch=-48,yaw=-35),False)
  if isinstance(a,u.SkyLight):
   c=a.get_component_by_class(u.SkyLightComponent);c.set_editor_property('mobility',u.ComponentMobility.MOVABLE);c.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);c.set_cubemap(E.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'));c.set_intensity(1.2)
  if isinstance(a,u.AmbientSound):
   name='Forest' if i<2 else 'Desert';music='_Music' in a.get_actor_label();a.audio_component.set_sound(Cues[name+('_Music' if music else '_Ambience')]);a.audio_component.set_editor_property('allow_spatialization',not music)
   if not music:a.audio_component.set_editor_property('attenuation_settings',atten)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().modify();world.get_world_settings().set_editor_property('default_game_mode',u.JejakGameMode)
 if i==0:
  u.SystemLibrary.execute_console_command(world,'BRUSH ADDVOLUME CLASS=/Script/NavigationSystem.NavMeshBoundsVolume')
  nav=next(a for a in A.get_all_level_actors() if isinstance(a,u.NavMeshBoundsVolume));nav.set_actor_location(u.Vector(0,0,150),False,False);nav.set_actor_scale3d(u.Vector(12,10,5))
  a=A.spawn_actor_from_class(u.AmbientSound,u.Vector());a.tags=['UASGenerated'];a.audio_component.set_sound(Cues['Forest_Music']);a.audio_component.set_volume_multiplier(.25);a.audio_component.set_editor_property('allow_spatialization',False)
 title,desc=Info[i]
 exhibit('Info',title,desc,(-60,-300,50),0,sound='Forest_Ambience' if i<2 else 'Desert_Ambience')
 exhibit('Toggle','CAHAYA DAN PARTIKEL','Pilih lagi untuk mengaktifkan atau mematikan cahaya aksen dan partikel. Graph Branch di BP_ToggleExhibit memeriksa status aktif sebelum mengubahnya.',(300,300,50),1)
 exhibit('Reset','RESET REPLIKA','Mengembalikan ketiga replika ke dudukannya. Pada desktop gunakan G untuk pegang/lepas; pada VR gunakan grip. Lepaskan objek sebelum reset.',(700,-300,50),2)
 destination=['Map_Game_1','Map_Game_2','Gallery'][i]
 exhibit('Portal','RUANG BERIKUTNYA','Gerbang membuka level berikutnya. Ketiga ruang juga tersedia melalui menu Escape.',(1100,100,50),2,destination=destination)
 if i==0:exhibit('Info','RERUNTUHAN - DIORAMA',Info[2][1],(500,700,50),2,sound='Desert_Ambience')
 # Three distinct particle assets per level, continuously visible in the scene.
 for j,name in enumerate(['PS_Fireflies','PS_WaterMist','PS_GoldDust']):
  emitter=A.spawn_actor_from_class(u.Emitter,u.Vector(200+j*350,-650 if i else -100,110));emitter.tags=['UASGenerated'];emitter.set_actor_label(name+'_Ambient');emitter.get_component_by_class(u.ParticleSystemComponent).set_template(E.load_asset('/Game/UAS/Particles/'+name))
 text('UAS_Welcome',title+'\nJEJAK DUA DUNIA | VIRTUAL MUSEUM',(-1150,0,310),26)
 text('UAS_Controls','WASD / Mouse : jelajah\nF / E : pilih objek | G : pegang\nT : teleport lantai | R : reset\nEsc : menu dan pilihan level',(-1135,0,215),16,yaw=0)
 for a in A.get_all_level_actors():
  a.modify()
  try:a.set_editor_property('is_spatially_loaded',False)
  except Exception:pass
 u.SystemLibrary.execute_console_command(world,'RebuildNavigation');L.save_all_dirty_levels();u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
E.save_directory('/Game/UAS',recursive=True)
u.log('UAS_CONTENT_COMPLETE')
