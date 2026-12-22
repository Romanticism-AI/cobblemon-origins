package origins.partybond.root;
/** Exact per-mark ephemeral cue, independent saved-world 180t ICD. No hidden tracking. */
final class HoundourPackCueWindow{
 private int since=-1,expires=-1;private boolean allyReady,soloSpent,consumed;
 void clear(){since=-1;expires=-1;allyReady=false;soloSpent=false;consumed=false;}
 void called(int t){clear();if(t>=0&&t<=Integer.MAX_VALUE-100){since=t;expires=t+100;}}
 boolean active(int t){return since>=0&&t>=since&&t<expires;}
 boolean triggerWindow(int t){return active(t)&&t-since<80;}
 boolean canAlly(int t){return triggerWindow(t)&&!allyReady&&!consumed;}
 boolean earnAlly(int t){if(!canAlly(t))return false;allyReady=true;return true;}
 boolean ownIntervening(int t){if(!active(t))return false;soloSpent=true;return true;}
 int bonus(int t,boolean solo,boolean cooldownReady){
   if(!active(t)||consumed)return 0;
   if(!solo)return allyReady?12:0;
   return triggerWindow(t)&&!soloSpent&&cooldownReady?6:0;
 }
 boolean consume(int bonus,int t,boolean solo){
   if(!active(t)||consumed||bonus!=(solo?6:12)||solo&&(soloSpent||!triggerWindow(t))||!solo&&!allyReady)return false;
   consumed=true;allyReady=false;soloSpent=true;return true;
 }
}
