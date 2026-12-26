# extrai as texturas de cor do pak01 e monta uma tira 512 x (512*8) em JPEG por mapa (camada = id de material)
import subprocess,sys,os,glob
from PIL import Image,ImageOps,ImageEnhance
L={'d2':['materials/de_dust/hr_dust/hr_dust_sand_03_color_psd_63ce384b','materials/de_dust/hr_dust/hr_dust_asphalt_05_color_psd_d881e2cd',
         'materials/de_dust/hr_dust/hr_dust_plaster_01_color_psd_d9f5dbb4','materials/de_dust/hr_dust/hr_dust_floortile_03_color_psd_6e2e6189',
         'materials/de_dust/hr_dust/hr_dust_concrete_02_color_psd_53d432d2','materials/models/props/de_dust/hr_dust/dust_kasbah/dust_kasbah_wood_planks_color_psd_9108b195',
         'materials/de_dust/hr_dust/hr_dust_plaster_01_color_psd_d9f5dbb4','materials/de_dust/hr_dust/hr_dust_plaster_01_color_psd_d9f5dbb4'],
   'mir':['materials/de_mirage/ground/ground_tileh_diffuse_color_psd_aa9ad780','materials/de_mirage/marble/de_mirage_marble_01_color_psd_7342b537',
          'materials/de_mirage/plaster/plaster_tan1_diffuse_color_psd_85adbb41','materials/de_mirage/plaster/plaster_blue1_diffuse_color_psd_c3bb4227',
          'materials/de_mirage/plaster/plaster_salmon1_diffuse_color_psd_b9d02d0e','materials/wood/woodfloor005a_color_tga_7fabf3e1',
          'materials/de_mirage/brick/brick_ver1_diffuse_color_psd_54ca765c','materials/de_mirage/hr_mirage/mirage_plaster_1_color_psd_44f88407']}
S=512
import numpy as np
def boost(im,tgt=26.):
  a=np.asarray(im).astype(np.float32);m=a.reshape(-1,3).mean(0);sd=a.mean(2).std();k=min(3.,max(1.,tgt/(sd+1e-6)))
  print(' sd',round(float(sd),1),'k',round(k,2));return Image.fromarray(np.clip(m+(a-m)*k,0,255).astype(np.uint8))
for mp,names in L.items():
  if len(sys.argv)>1 and mp not in sys.argv[1:]:continue
  strip=Image.new('RGB',(S,S*len(names)))
  for i,n in enumerate(names):
    png='tex/'+n+'.png'
    if not os.path.exists(png):
      subprocess.run(['./vrf/Source2Viewer-CLI','-i','pak/pak01_dir.vpk','-f',n+'.vtex_c','-o','tex/','-d'],capture_output=True)
    im=Image.open(png).convert('RGB').resize((S,S),Image.LANCZOS);im=boost(im)
    strip.paste(im,(0,S*i));print(mp,i,n.split('/')[-1],im.size)
  strip.save(f'{mp}-tex.jpg',quality=82,optimize=True);print(mp,os.path.getsize(f'{mp}-tex.jpg'))
