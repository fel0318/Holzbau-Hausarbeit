export const BX=22,BY=23;
export const STOREYS=[
 {k:'s1',z:-4,b:'S',name:'Garage & wine cellar',es:'Sótano',note:'Residents’ cars, bicycle store and the shared bodega.',pal:'A'},
 {k:'p0',z:.02,b:'PB',name:'Lobby, café & boutique',es:'Planta baja',note:'The entrance from the plaza, a corner café and a small shop.',pal:'A'},
 {k:'p1',z:5,b:'1',name:'Residents’ club',es:'Planta 1',note:'Pool and hammam, gym, cinema and a shared workspace.',pal:'A'},
 {k:'ra',z:9,b:'2',name:'Residence Castizo',es:'Planta 2',note:'Oxblood, ochre and hydraulic tile, after the old Madrid apartments.',pal:'castizo'},
 {k:'rb',z:12.6,b:'3',name:'Residence Mediterráneo',es:'Planta 3',note:'Pale oak, linen and travertine.',pal:'mediterraneo'},
 {k:'ra',z:16.2,b:'4',name:'Residence Nogal',es:'Planta 4',note:'Walnut floors, black marble and petrol velvet.',pal:'nogal'},
 {k:'rb',z:19.8,b:'5',name:'Residence Galería',es:'Planta 5',note:'A collector’s home in plaster pink and bottle green.',pal:'galeria'},
 {k:'ra',z:23.4,b:'6',name:'Residence Azul',es:'Planta 6',note:'Ink blue cabinetry against white marble.',pal:'azul'},
 {k:'p7',z:27,b:'Át',name:'Penthouse',es:'Ático',note:'One home with terraces to the south and west, over the Puerta de Alcalá.',pal:'atico'},
 {k:'p8',z:30.8,b:'Az',name:'Rooftop pool',es:'Azotea',note:'Pool, pergola and bar above the city.',pal:'A'}];
export const TOP=36;
// phones and small tablets get their own lighter files (build/mobile.mjs, build/mobile_tex.py); ?lite=1 or ?lite=0 forces it either way
const q=typeof location==='undefined'?new URLSearchParams():new URLSearchParams(location.search);
export const SMALL=q.has('lite')?q.get('lite')!=='0':typeof matchMedia!=='undefined'&&matchMedia('(pointer: coarse)').matches&&Math.min(screen.width,screen.height)<1000;
const PHONE_TEX=new Set('art fac0 fac0_m fac1 fac1_m fac2 fac2_m fac3 fac3_m fac4 fac4_m fac5 fac5_m hidra m_lounge marble marquina slabs viola x_ashlar x_ashlar_n x_asphalt x_asphalt_n x_boucle x_boucle_n x_brick x_concrete x_floorc x_grass x_grass_n x_leaf x_leaf_n x_limestone x_limestone_n x_oak x_oak_n x_oakh x_oakh_n x_oakp x_paving x_paving_n x_plaster_n x_rooftile x_rooftile_n x_slabs x_slabs_n x_teak x_travertine x_walnut zellige zellige_n'.split(' '));
export const texUrl=n=>`assets/${SMALL&&PHONE_TEX.has(n)?'m/':''}tex/${n}.webp`,big=SMALL?'assets/m/':'assets/';
