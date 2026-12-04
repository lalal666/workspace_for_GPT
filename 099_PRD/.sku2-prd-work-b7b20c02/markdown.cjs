const fs = require("fs"), path = require("path"), { pathToFileURL }=require("url");
(async () => {
  const deps=path.join(process.env.USERPROFILE,".cache","codex-runtimes","codex-primary-runtime","dependencies","node","node_modules");
  const {marked} = await import(pathToFileURL(path.join(deps,"marked","lib","marked.esm.js")));
  const input=JSON.parse(fs.readFileSync(path.join(__dirname,"mdparts.json"),"utf8"));
  const result={};
  for(const [id,s] of Object.entries(input)) result[id]=marked.parse(s,{gfm:true});
  fs.writeFileSync(path.join(__dirname,"mdhtml.json"),JSON.stringify(result),"utf8");
})();
