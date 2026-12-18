const BASE='/api/v1';
export async function req(token,path,{method='GET',body,signal}={}){
  const headers={Authorization:'Bearer '+token};
  if(body!==undefined && !(body instanceof FormData)){headers['Content-Type']='application/json';body=JSON.stringify(body);}
  const res=await fetch(BASE+path,{method,headers,body,signal});
  if(!res.ok){
    let detail;try{detail=(await res.json()).detail;}catch{detail='Error HTTP '+res.status;}
    if(Array.isArray(detail)) detail=detail.map(x=>x.msg).join('; ');
    throw Error(typeof detail==='string'?detail:'Petición no válida');
  }
  return res.json();
}
export async function blob(token,path){
  const res=await fetch(BASE+path,{headers:{Authorization:'Bearer '+token}});
  if(!res.ok) throw Error('Archivo no disponible ('+res.status+')');
  return res.blob();
}
