(() => {
  "use strict";
  const stage = document.getElementById("stage");
  const standby = document.getElementById("standby");
  const area = document.getElementById("playerArea");
  const consent = document.getElementById("consent");
  const status = document.getElementById("status");
  const art = document.getElementById("art");
  const c = art.getContext("2d");
  let session = null, player = null, enabled = false, ready = false;
  let loadToken = 0, appliedRevision = -1, appliedVideo = null, wantedPlaying = null;
  let active = true;
  const validId = id => typeof id === "string" && /^[A-Za-z0-9_-]{11}$/.test(id);
  const own = (v,k) => Object.prototype.hasOwnProperty.call(v,k);
  function checked(v) {
    if (!v || typeof v !== "object" || Object.getPrototypeOf(v) !== Object.prototype ||
        Object.keys(v).sort().join(",") !== "basePositionMs,playing,revision,sampledAtMs,videoId" ||
        !own(v,"videoId") || !validId(v.videoId) ||
        !Number.isSafeInteger(v.revision)||v.revision<0 ||
        typeof v.playing!=="boolean" ||
        !Number.isSafeInteger(v.basePositionMs)||v.basePositionMs<0||v.basePositionMs>7200000 ||
        !Number.isSafeInteger(v.sampledAtMs)||v.sampledAtMs<0) return null;
    return Object.freeze({...v});
  }
  function show(s) { status.textContent = s; }
  function standbyMode(s) {
    area.hidden = true; standby.hidden = false; consent.hidden = false;
    consent.disabled = !session || !active; show(s);
  }
  function destroyPlayer() {
    ++loadToken;
    if (player && typeof player.destroy === "function") player.destroy();
    player=null;ready=false;enabled=false;appliedRevision=-1;appliedVideo=null;wantedPlaying=null;
    area.replaceChildren(Object.assign(document.createElement("div"),{id:"player"}));
  }
  function receive(raw) {
    const next = checked(raw);
    if (!next || (session && next.revision <= session.revision)) return false;
    session=next; consent.disabled=!active;
    if (!enabled) show("Sesión preparada. Pulsa para conectarte al reproductor oficial.");
    if (ready && active) apply();
    return true;
  }
  function apply() {
    if (!player || !ready || !active || !session || session.revision<=appliedRevision) return;
    const s=session;
    if (appliedVideo !== s.videoId) {
      // Cue the selected video through official API. Viewer retains standard Play/ads/controls.
      player.cueVideoById({videoId:s.videoId,startSeconds:s.basePositionMs/1000});
      appliedVideo=s.videoId;wantedPlaying=s.playing;
      // Do not autoplay/seek across ads. User can choose Play using official controls.
    } else if (wantedPlaying !== s.playing) {
      // Host pause is respected; remote resume never defeats autoplay/consent.
      if (!s.playing) player.pauseVideo();
      wantedPlaying=s.playing;
    }
    // Same-video host seek is deliberately not automatic: cannot seek during ads or fight viewer controls.
    appliedRevision=s.revision;
  }
  function connect() {
    if (!enabled || !active || !session || !window.YT || !YT.Player) return;
    const token=++loadToken;
    area.hidden=false;standby.hidden=true;
    player=new YT.Player("player",{
      width:"100%",height:"100%",
      playerVars:{autoplay:0,controls:1,enablejsapi:1,origin:location.origin,playsinline:1},
      events:{
        onReady:()=>{if(token!==loadToken)return;ready=true;apply();},
        onError:e=>{if(token!==loadToken)return;const code=Number(e.data);destroyPlayer();standbyMode("YouTube no permite cargar esta sesión ("+code+"). Abre el vídeo por los medios oficiales.");},
        onAutoplayBlocked:()=>{/* official controls stay visible; no override */}
      }
    });
  }
  function enable() {
    if(!session||!active||enabled)return;
    const r=stage.getBoundingClientRect();
    if(r.width<480||r.height<270){show("Acerca el visor: mínimo de prueba 480 × 270.");return;}
    enabled=true;consent.disabled=true;
    if(window.YT&&YT.Player){connect();return;}
    show("Conectando al reproductor oficial...");
    // No YouTube request before deliberate click. Browser sets Referer; never fake it.
    window.onYouTubeIframeAPIReady=()=>{if(enabled&&active)connect();};
    if (!document.getElementById("youtube-api")) {
      const s=document.createElement("script");s.id="youtube-api";s.src="https://www.youtube.com/iframe_api";
      s.onerror=()=>{destroyPlayer();s.remove();standbyMode("No se pudo cargar YouTube. Puedes reintentar.");};
      document.head.append(s);
    }
  }
  consent.addEventListener("click",enable);
  new ResizeObserver(()=>{if(enabled&&(stage.clientWidth<480||stage.clientHeight<270)){destroyPlayer();standbyMode("Visor demasiado pequeño. Reproductor cerrado.");}}).observe(stage);
  // Only top-level packaged page exposes this bridge. No user-provided JS, URLs or iframe access.
  // Native integration must additionally authenticate channel and reject old connection generation.
  Object.defineProperty(window,"NekoCinema",{value:Object.freeze({
    receive,
    setVisible(v){
      if(typeof v!=="boolean")return false;
      if(active===v)return true;
      active=v;
      if(!v){destroyPlayer();standbyMode("Sala fuera de vista. Reproductor cerrado.");}
      else {standbyMode(session?"Sesión preparada. Pulsa para conectarte.":"Sin sesión programada. Pantalla en espera.");}
      return true;
    },
    disconnect(){session=null;destroyPlayer();standbyMode("Sesión cerrada.");},
    detail(){return {active,enabled,ready,revision:session?.revision??-1,videoId:session?.videoId??null};}
  }),writable:false,configurable:false});
  // Completely original standby art: never a copied movie, brand or music.
  function draw(t) {
    if(!standby.hidden&&active){
      c.fillStyle="#142139";c.fillRect(0,0,640,360);
      c.fillStyle="#213750";c.beginPath();c.moveTo(420,0);c.lineTo(640,0);c.lineTo(640,360);c.lineTo(205,360);c.closePath();c.fill();
      c.fillStyle="#2e5267";c.beginPath();c.moveTo(515,0);c.lineTo(640,0);c.lineTo(640,360);c.lineTo(365,360);c.closePath();c.fill();
      c.lineWidth=2;c.strokeStyle="#657e86";c.beginPath();c.moveTo(0,325);c.lineTo(640,325);c.stroke();
      const p=((t/1000)%5)/5;c.fillStyle="#b18d65";c.fillRect(420+100*p,324,52,2);
      c.fillStyle="#e1b573";c.beginPath();c.arc(540,93,26,0,Math.PI*2);c.fill();
      c.fillStyle="#f2d89e";c.beginPath();c.arc(540,93,22,0,Math.PI*2);c.fill();
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
})();
