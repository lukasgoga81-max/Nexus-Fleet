const fs=require('fs'),crypto=require('crypto'),zlib=require('zlib');
const source=fs.readFileSync('nf/app.html'),data=zlib.gzipSync(source,{level:9});
const version=process.argv[2]||'0.3.0',minShell='0.3.0',format='nf-update-1',sha256=crypto.createHash('sha256').update(data).digest('hex');
const sig=crypto.sign('sha256',Buffer.from([format,version,minShell,sha256].join('\n')),{key:fs.readFileSync('signing/update.pem'),dsaEncoding:'ieee-p1363'}).toString('base64');
const m={format,version,minShell,sha256,sig,file:'NEXUS-FLEET-'+version+'.nfu'};
fs.writeFileSync('nf/latest.json',JSON.stringify(m));
fs.writeFileSync('nf/'+m.file,JSON.stringify({...m,data:data.toString('base64')}));
