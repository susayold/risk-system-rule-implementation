import fs from 'node:fs'
import {build} from 'vite'
await build()
fs.cpSync('dist/lab-assets','lab-assets',{recursive:true})
fs.copyFileSync('dist/index.html','index.html')
