"use strict";
const QC=(()=>{
 const contract=/* ENCOUNTER_DATA */;
 const state={phase:0,deck:false,crossed:false,pulseEnd:0,shelterSince:0,east:false,center:false};
 const key="origins.qc:"+contract.revision;
 let canStore=false;
 try{sessionStorage.setItem(key+":ping","1");sessionStorage.removeItem(key+":ping");canStore=true;}catch{}
 function save(){if(canStore)try{
  sessionStorage.setItem(key,JSON.stringify({phase:state.phase===3?2:state.phase,deck:state.deck,crossed:state.crossed}));
 }catch{}}
 function clear(){if(canStore)try{sessionStorage.removeItem(key);}catch{}}
 function load(){
  Object.assign(state,{phase:0,deck:false,crossed:false,pulseEnd:0,shelterSince:0,east:false,center:false});
  if(!canStore)return;
  try{
   const v=JSON.parse(sessionStorage.getItem(key));
   if(!v||!Number.isInteger(v.phase)||![0,1,2,4,5,6].includes(v.phase))return;
   if(v.deck!==(v.phase>=5)||v.crossed!==(v.phase===6||v.phase===5&&v.crossed===true))return;
   Object.assign(state,{phase:v.phase,deck:v.deck,crossed:v.crossed});
  }catch{}
 }
 function point(id){return contract.points[id];}
 function inCell(v,p){return v.h===p.y&&Math.abs(v.x-p.x-.5)<=.49&&Math.abs(v.z-p.z-.5)<=.49;}
 function go(phase){state.phase=phase;save();}
 function update(now,v,out){
  if(state.phase===3){
   if(inCell(v,point("shelter"))&&state.shelterSince===0)state.shelterSince=now;
   else if(!inCell(v,point("shelter")))state.shelterSince=0;
   if(now>=state.pulseEnd){
    if(state.shelterSince&&state.shelterSince<=state.pulseEnd-1000&&inCell(v,point("shelter"))){
     go(4);out("El pulso se disipa contra el banco lateral. Vuelve al canal seco y libera el contrapeso.");
    }else{
     go(2);out("El pulso superó la marca. Quédate en el margen, vuelve a la marca seca y prueba otra vez. No perdiste nada.");
    }
    state.shelterSince=0;state.pulseEnd=0;
   }
  }
  if(state.phase===5&&!state.crossed){
   const on=(key)=>{const p=point(key);return v.h===p.y&&Math.floor(v.x)===p.x&&Math.abs(v.z-p.z-.5)<=1.49;};
   if(on("deck_east")){state.east=true;state.center=false;}
   if(state.east&&on("deck_mid"))state.center=true;
   if(state.center&&on("deck_west")){
    state.crossed=true;save();out("Cruce de servicio verificado. Lleva el parte al refugio.");
   }
  }
 }
 function action(k,now,emit){
  if(state.phase===0&&k==="guide"){go(1);emit("Guardia: lee el medidor al este. Las bandas claras marcan el lado seco. Dentro, busca dónde el cauce deja una repisa lateral.");return true;}
  if(state.phase===1&&k==="survey"){go(2);emit("Las dos bandas están por debajo de la viga. Entra y encontrarás la marca de ensayo antes de la cámara. La repisa seca queda a la derecha del canal.");return true;}
  if(state.phase===2&&k==="apply"){
   state.pulseEnd=now+contract.pressure_ms;state.shelterSince=0;state.phase=3;
   emit("Ensayo de crecida: ve a la repisa seca lateral. Mantente allí hasta el final del pulso.");return true;
  }
  if(state.phase===4&&k==="lever"){state.deck=true;go(5);emit("Se liberó el contrapeso. Baja siguiendo las balizas a la pasarela; cruza de este a oeste por cualquiera de las tres tablas.");return true;}
  if(state.phase===5&&k==="guide"){
   if(!state.crossed){emit("Para cerrar el parte, verifica primero el cruce de servicio de este a oeste.");return false;}
   go(6);emit("Parte cerrado: la cámara y el cruce de servicio quedan en funcionamiento. Sin moneda, botín ni recompensa repetible.");return true;
  }
  if(k==="lever"&&state.phase<4){emit("El contrapeso no se suelta sin verificar la repisa durante el pulso.");return false;}
  emit("Aquí no corresponde otra maniobra en este momento.");return false;
 }
 function objective(now){
  return ({
   0:"Habla con la guardia del refugio.",
   1:"Cruza por el malacate y lee el medidor de crecidas.",
   2:"Entra en la galería. Ensaya el pulso en la marca seca del primer giro.",
   3:"Pulso en "+Math.max(0,Math.ceil((state.pulseEnd-now)/1000))+" s. Refúgiate en la repisa lateral y permanece allí hasta que termine.",
   4:"Pulso superado. Libera el contrapeso de la cámara seca.",
   5:state.crossed?"Lleva el parte al refugio.":"Baja por la ribera este y verifica el cruce de servicio de este a oeste por la hilera central.",
   6:"Parte cerrado. La pasarela de servicio está operativa en esta sesión."
  })[state.phase];
 }
 function next(){return ({0:"guide",1:"survey",2:"apply",4:"lever",5:"guide"})[state.phase]??null;}
 function display(key){return ({guide:"Guardia del Cauce",survey:"Medidor de crecidas",apply:"Marca seca de ensayo",lever:"Contrapeso",shelter:"Repisa lateral"})[key]??"";}
 return {state,pressureMs:contract.pressure_ms,point,action,update,objective,next,display,load,clear,save,enabled:()=>canStore};
})();

