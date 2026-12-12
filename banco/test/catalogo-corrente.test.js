'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {fotografiaCorrente}=require('../catalogo-corrente');
const ROOT=path.resolve(__dirname,'../..');
test('fotografia corrente: esiste ed è quella indicata nel file di configurazione',()=>{
 const f=fotografiaCorrente(),indice=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/catalogo-corrente.json'),'utf8'));
 assert.equal(f,path.join(ROOT,indice.file));assert.ok(fs.existsSync(f));
});
test('fotografia corrente: il Dockerfile del generatore locale copia lo stesso file',()=>{
 const indice=JSON.parse(fs.readFileSync(path.join(ROOT,'banco/catalogo-corrente.json'),'utf8'));
 const docker=fs.readFileSync(path.join(ROOT,'Dockerfile.generatore-locale'),'utf8');
 assert.ok(docker.includes(`COPY ${indice.file} ${indice.file}`),'Dockerfile non allineato a banco/catalogo-corrente.json');
});
