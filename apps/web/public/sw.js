/* LotoGames identity laboratory. Network only; no CacheStorage or offline credentials. */
self.addEventListener('fetch',event=>{
 const request=event.request;
 const url=new URL(request.url);
 if(request.method!=='GET'||url.origin!==self.location.origin||!url.pathname.startsWith('/app/'))return;
 event.respondWith(fetch(request,{cache:'no-store'}));
});
