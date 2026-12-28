'use strict'
// Keep message keys separate from author content, API identifiers and saved form values.
const languageKey='writingRoom.language'
const locales={zh:'zh-CN',en:'en',ja:'ja'}
const roomWords=new Map()
const roomLanguage={
 default:document.documentElement.dataset.roomDefault||'zh',
 manual:document.documentElement.dataset.roomManual||'',
 source:document.documentElement.dataset.roomSource||'system'
}
let uiLanguage=readLanguage()
function readLanguage(){
 try{const v=localStorage.getItem(languageKey);if(Object.hasOwn(locales,v))return v}catch{}
 if(Object.hasOwn(locales,roomLanguage.manual))return roomLanguage.manual
 return Object.hasOwn(locales,roomLanguage.default)?roomLanguage.default:'zh'
}
function addWords(source){
 for(const raw of source.split('\n')){
  if(!raw.trim())continue
  const fields=raw.split('|').map(s=>s.trim())
  if(fields.length!==3||fields.some(s=>!s)){console.warn('Incomplete translation',fields[0]);continue}
  const [zh,en,ja]=fields
  if(!roomWords.has(zh))roomWords.set(zh,{zh,en,ja})
 }
}
function ui(key,...params){
 if(key==null)return ''
 const s=roomWords.get(key)?.[uiLanguage]??String(key)
 return params.length?s.replace(/\{(\d+)\}/g,(all,i)=>i<params.length?String(params[i]):all):s
}
Object.defineProperty(ui,'lang',{get:()=>uiLanguage})
document.documentElement.lang=locales[uiLanguage]

function skillProfile(){
 return S?.skillLocales?.[uiLanguage]??{keys:uiLanguage==='zh'?B?.cfg.skills||[]:[],disabled:uiLanguage==='zh'?[]:B?.cfg.skills||[],switched:0}
}
function activeSkills(){return skillProfile().keys}
