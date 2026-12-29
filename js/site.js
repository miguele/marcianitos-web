// Progressive enhancement: native navigation and image links work without JavaScript.
const menu=document.querySelector(".language-menu");
if(menu){document.addEventListener("pointerdown",e=>{if(!menu.contains(e.target))menu.open=false;});menu.addEventListener("keydown",e=>{if(e.key==="Escape"&&menu.open){menu.open=false;menu.querySelector("summary").focus();}});}
const dialog=document.querySelector(".image-dialog");
if(dialog&&typeof dialog.showModal==="function"){const preview=dialog.querySelector("img"),close=dialog.querySelector("button");let opener;
document.querySelectorAll("a.zoomable").forEach(a=>a.addEventListener("click",e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();const source=a.querySelector("img");opener=a;preview.src=a.href;preview.alt=source.alt;preview.width=source.width;preview.height=source.height;dialog.showModal();close.focus();}));
close.addEventListener("click",()=>dialog.close());dialog.addEventListener("click",e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});dialog.addEventListener("close",()=>{preview.removeAttribute("src");if(opener)opener.focus();});}
