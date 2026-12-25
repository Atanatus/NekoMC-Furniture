// Dev/probe only: a tiny loopback host for the packaged original HTML. No media proxy or fetching.
import http from "node:http";
import fs from "node:fs/promises";
import {fileURLToPath} from "node:url";
const assets=new Map([["/","index.html"],["/screen.css","screen.css"],["/cinema.js","cinema.js"]]);
const content={"index.html":"text/html; charset=utf-8","screen.css":"text/css; charset=utf-8","cinema.js":"text/javascript; charset=utf-8"};
const port=Number(process.env.PORT??"0");
const server=http.createServer(async(req,res)=>{
  if(req.method!=="GET")return res.writeHead(405).end();
  if(req.headers.host!==`127.0.0.1:${server.address().port}`)return res.writeHead(403).end();
  const file=assets.get(req.url);
  if(!file)return res.writeHead(404).end();
  res.writeHead(200,{"Content-Type":content[file],"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"strict-origin-when-cross-origin","Content-Security-Policy":"default-src 'none'; script-src 'self' https://www.youtube.com; style-src 'self'; frame-src https://www.youtube.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'","Permissions-Policy":"camera=(), microphone=(), geolocation=()"});
  res.end(await fs.readFile(fileURLToPath(new URL(file,import.meta.url))));
});
server.listen(port,"127.0.0.1",()=>console.log(`http://127.0.0.1:${server.address().port}`));
