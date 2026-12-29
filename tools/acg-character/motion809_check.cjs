// Use the unmodified 808B measurement gate and the 809 room pins.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.env.ROOM809||'809';
assert(/^809[bc]?$/.test(tag));
const source=fs.readFileSync(path.join(__dirname,'motion808_check.cjs'),'utf8')
 .replace("process.env.ROOM808||'808'","process.env.ROOM809||'809'")
 .replace('807b|808[a-z]?','809[bc]?')
 .replace("variant==='807b'?'807.json':'808.json'","'809.json'")
 .replace("['808b','808c','808d','808e'].includes(variant)","true");
new Function('require','__dirname','process',source)(require,__dirname,process);
