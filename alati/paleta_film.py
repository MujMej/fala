"""Generiše CSS i HTML za animiranu paletu na naslovnoj (jedan 'filmić' u petlji)."""
import json, re, sys
T=14.0  # trajanje cijelog filmića u sekundama
# (ključ, lijevo%, gore%, širina%, naslov, cijena, smjer odlaska poklopca dx%,dy%)
L=[("bijela",65.889,26.726,15.778,"Čvrsti parfem","10 KM",(-20,-95)),
   ("narandzasta",76.444,48.218,18.889,"Topli melem","10 KM",(70,-55)),
   ("zlatna",67.111,70.824,20.889,"Guz-i-lica","13 KM",(75,40)),
   ("zelena",31.111,71.269,25.333,"Hladni melem","25 KM",(-70,45))]
HW=900/898
def pc(t): return f"{t/T*100:.2f}%"
css=[]
css.append(f""".paleta-film{{position:relative;display:block;color:inherit;text-decoration:none}}
.paleta-anim{{position:relative;transform-origin:30.9% 49.8%;filter:drop-shadow(0 18px 26px rgba(40,30,60,.2));animation:prst {T}s ease-in-out infinite}}
.paleta-anim .drvo{{opacity:.9}}
@keyframes prst{{0%,100%{{transform:rotate(-6deg) scale(1)}}25%{{transform:rotate(-1deg) scale(1.01)}}50%{{transform:rotate(-8deg) scale(1.02)}}75%{{transform:rotate(-12deg) scale(1.01)}}}}
.hero figure .paleta-anim img{{aspect-ratio:auto;object-fit:contain;box-shadow:none;border-radius:0;transform:none;display:block;width:100%;height:auto}}
.hero figure .paleta-anim img.lid{{position:absolute;filter:drop-shadow(0 2px 2px rgba(40,30,20,.35));will-change:transform;animation:{T}s cubic-bezier(.45,.05,.3,1) infinite both}}
.paleta-anim .etiketa{{position:absolute;transform:translate(-50%,-50%);background:var(--frame);color:#2e2a38;border-radius:999px;padding:.35em .8em;font:500 clamp(.62rem,1.6vw,.85rem)/1.15 var(--body);white-space:nowrap;box-shadow:0 6px 16px rgba(40,30,60,.18);text-align:center;opacity:0;animation:{T}s ease-out infinite both;pointer-events:none}}
.paleta-anim .etiketa b{{display:block;font:italic 600 1.15em var(--display)}}
.paleta-anim .miris{{position:absolute;width:6%;transform:translate(-50%,-100%);opacity:0;animation:{T}s ease-out infinite both;pointer-events:none}}
.paleta-cta{{display:block;width:max-content;margin:6px auto 0;padding:.6em 1.2em;border-radius:999px;background:var(--on-deep);color:var(--deep);font:500 .95rem var(--body);animation:cta {T}s ease-in-out infinite both}}
@keyframes cta{{0%,{pc(9.6)}{{transform:scale(1);box-shadow:0 0 0 0 rgba(168,57,90,0)}}{pc(10.4)}{{transform:scale(1.08);box-shadow:0 0 0 10px rgba(168,57,90,.18)}}{pc(11.2)}{{transform:scale(1);box-shadow:0 0 0 18px rgba(168,57,90,0)}}{pc(12)}{{transform:scale(1.05)}}{pc(12.6)},100%{{transform:scale(1)}}}}""")
html=[]
for i,(k,x,y,w,nas,cij,(dx,dy)) in enumerate(L):
    s=0.6+1.6*i           # počinje odvrtanje
    up=s+0.9              # poklopac skinut
    lab=up+0.2
    cl=8.4+0.25*i         # počinje zatvaranje
    shut=cl+0.9
    css.append(f"""@keyframes lid-{k}{{0%,{pc(s)}{{transform:none;filter:drop-shadow(0 2px 2px rgba(40,30,20,.35))}}
 {pc(s+0.45)}{{transform:rotate(-90deg) scale(1.03)}}
 {pc(up)},{pc(cl)}{{transform:translate({dx}%,{dy}%) rotate(-170deg) scale(1.08);filter:drop-shadow(12px 20px 14px rgba(40,30,20,.3))}}
 {pc(shut-0.35)}{{transform:rotate(-60deg) scale(1.03)}}
 {pc(shut)},100%{{transform:none;filter:drop-shadow(0 2px 2px rgba(40,30,20,.35))}}}}
@keyframes et-{k}{{0%,{pc(lab)}{{opacity:0;transform:translate(-50%,-30%) scale(.8)}}
 {pc(lab+0.35)}{{opacity:1;transform:translate(-50%,-50%) scale(1.06)}}
 {pc(lab+0.6)},{pc(cl-0.3)}{{opacity:1;transform:translate(-50%,-50%) scale(1)}}
 {pc(cl)},100%{{opacity:0;transform:translate(-50%,-60%) scale(.9)}}}}
@keyframes mi-{k}{{0%,{pc(up)}{{opacity:0;transform:translate(-50%,-60%) scale(.8)}}
 {pc(up+0.5)}{{opacity:.75}}
 {pc(up+2.2)},100%{{opacity:0;transform:translate(-50%,-220%) scale(1.3)}}}}""")
    cx=x+w/2; cy=y+w*HW/2
    html.append(f'        <img class="lid" src="images/poklopac-{k}.webp" alt="" style="left:{x}%;top:{y}%;width:{w}%;animation-name:lid-{k}" width="{round(w*9)}" height="{round(w*9)}">')
    html.append(f'        <svg class="miris" viewBox="0 0 20 60" style="left:{cx+w*0.18:.2f}%;top:{cy-w*0.1:.2f}%;animation-name:mi-{k}" aria-hidden="true"><path d="M10 58c-8-8 8-14 0-22s8-14 0-22 4-10 2-12" fill="none" stroke="#fffaf2" stroke-width="2.4" stroke-linecap="round"/></svg>')
    html.append(f'        <span class="etiketa" style="left:{cx:.2f}%;top:{cy:.2f}%;animation-name:et-{k}" aria-hidden="true"><b>{nas}</b>{cij}</span>')
css.append("@media (prefers-reduced-motion:reduce){.paleta-anim,.hero figure .paleta-anim img.lid,.paleta-cta{animation:none}.paleta-anim .etiketa,.paleta-anim .miris{display:none}}")
markup=f'''      <a class="paleta-film" href="#granap" aria-label="Uđi u granap: čvrsti parfem, topli melem, Guz-i-lica i hladni melem">
      <div class="paleta-anim">
        <img class="paleta" src="images/paleta-otvorena.webp" alt="" width="900" height="898">
{chr(10).join(html)}
      </div>
      <span class="paleta-cta">Zaviri u granap →</span>
      </a>'''
p="src/body.html"; s=open(p).read()
a=s.index(".paleta-anim{position:relative;"); b=s.index("\n",s.index("@media (prefers-reduced-motion:reduce){.hero figure .paleta-anim img.lid"))
s=s[:a]+"\n".join(css)+s[b:]
a=s.index('      <div class="paleta-anim"'); b=s.index("      </div>\n    </figure>",a)+len("      </div>\n")
s=s[:a]+markup+"\n"+s[b:]
open(p,"w").write(s)
