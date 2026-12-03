#!/usr/bin/env node
/* Run after build_crystal_viewer_v11.py. Requires only Node.js built-ins. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),folder=path.join(root,'visualizations/crystal_v11');
const data=JSON.parse(fs.readFileSync(path.join(folder,'geometry.json'),'utf8'));
const renderer=fs.readFileSync(path.join(__dirname,'crystal_renderer_v11.js'),'utf8');
const svg=vm.runInNewContext('const CRYSTAL_DATA='+JSON.stringify(data)+';\n'+renderer+'\nCrystalScene.paperSVG();');
fs.writeFileSync(path.join(folder,'paper_figure.svg'),svg);
console.log('Rendered selected orthographic camera: azimuth -35 deg, elevation 16 deg.');
