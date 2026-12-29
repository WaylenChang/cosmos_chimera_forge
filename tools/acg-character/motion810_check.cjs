// Use the original 809C audit. Save initialization and every cold observation too.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.env.ROOM810||'810';
assert(/^810[pqrbcdef]?$/.test(tag));
const source=fs.readFileSync(path.join(__dirname,'motion808_check.cjs'),'utf8')
 .replace("process.env.ROOM808||'808'","process.env.ROOM810||'810'")
 .replace('807b|808[a-z]?','810[pqrbcdef]?')
 .replace("variant==='807b'?'807.json':'808.json'","'810.json'")
 .replace("['808b','808c','808d','808e'].includes(variant)","true")
 .replace("\nnew Function('require','__dirname','process',code)(require,__dirname,process);","\nreturn code;");
let code=new Function('require','__dirname','process',source)(require,__dirname,process);
function change(a,b){assert.equal(code.split(a).length,2,a);code=code.replace(a,()=>b)}
change("&&!!views[0].bendBands","&&['ready','paused'].includes(window.boot810?.phase)&&!!views[0].bendBands");
change("save('mount',mount);","save('boot',await ev('window.boot810'));save('mount',mount);");
change('const mark=engine.presented806;',`const mark=engine.presented806;
   if(mark.timing810)frame.timing810=mark.timing810;
   if(!warm&&frame.lanes.length===0&&mark.done810)frame.lanes=mark.done810;`);
change('if(!warm&&frame.steps-initial>=96)','if(!warm)cold.push(frame);if(!warm&&frame.steps-initial>=96)');
change('return {summary,marks,start,end,warm};','return {summary,marks,start,end,warm,cold,first,initial};');
new Function('require','__dirname','process',code)(require,__dirname,process);
