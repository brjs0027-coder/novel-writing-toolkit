'use strict'
// Optional Mac menu handoff. This URL cannot trigger installation, a native
// process, a job or a model request. Never displace a dialog opened by the user.
;(()=>{
 addWords(`
Mac 桌面悬浮窗|Mac desktop companion|Mac のデスクトップ表示
请先开启 Mac 桌面悬浮窗|Enable the Mac desktop companion first.|先に Mac のデスクトップ表示をオンにしてください。
Mac 悬浮窗需要已有的 Swift 编译器，仍可使用网页桌宠。|The Mac overlay needs a Swift compiler. The browser companion is still available.|Mac のフローティング表示には Swift コンパイラが必要です。ブラウザ版はそのまま使えます。
Mac 桌宠启动失败，请运行 Launch.command --check-native。|The Mac companion could not start. Run Launch.command --check-native.|Mac 版マスコットを起動できませんでした。Launch.command --check-native を実行してください。
已允许显示。可点「移到桌面」重新打开。|Enabled. Choose “To desktop” to reopen the companion.|表示を許可しました。「デスクトップへ」で再び開けます。
正在准备 Mac 桌宠，首次启动可能需要一点时间。|Preparing the Mac companion. The first launch can take a moment.|Mac 版マスコットを準備中です。初回は少し時間がかかります。
`)
 const url=new URL(location.href)
 if(url.searchParams.get('pet')!=='play'||url.hostname!=='127.0.0.1'||url.hash)return
 url.searchParams.delete('pet')
 history.replaceState(history.state,'',url)
 const start=performance.now()
 const wait=()=>{
  if(performance.now()-start>15000||dlg.open||dirty||H&&!H.local)return
  if(!H?.local||!live?.loaded()||!C||changing||!desktopStatus||desktopStatus.active){
   setTimeout(wait,150)
   return
  }
  if(desktopStatus.platform!=='darwin'||typeof acts.petPlay!=='function')return
  acts.theater()
  if($('stage')&&dlg.open)acts.petPlay()
 }
 setTimeout(wait,100)
})()
