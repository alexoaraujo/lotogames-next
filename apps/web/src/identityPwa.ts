// Only the isolated same-origin identity lab may register this worker.
export async function registerIdentityPwa():Promise<void>{
 if(location.origin!=='https://localhost:7043'||!location.pathname.startsWith('/app/'))return;
 const link=document.createElement('link');
 link.rel='manifest';link.href='/app/manifest.webmanifest';document.head.append(link);
 if(!('serviceWorker'in navigator))return;
 try{await navigator.serviceWorker.register('/app/sw.js',{scope:'/app/',updateViaCache:'none'});}
 catch{console.warn('Instalação PWA indisponível neste navegador.');}
}
