package origins.partybond.root;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
/** OFF exact single per-victim coordinator writer for previously weakened native hostile's ordinary basic. */
final class NativeSouthernWeakenDebit{
 interface Authority{NativeSouthernWeakenBank.Attack current(MinecraftServer s,class_3218 w,class_3222 v,class_1282 src,int t);boolean exact(NativeSouthernWeakenBank b,NativeSouthernWeakenBank.Head h,NativeSouthernWeakenBank.Attack a,int t);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 victim;private final NativeSouthernWeakenBank bank;private final Authority authority;
 private NativeSouthernWeakenBank.Debit pending;private boolean busy,retired;private float hp,abs;
 NativeSouthernWeakenDebit(MinecraftServer s,class_3218 w,class_3222 v,NativeSouthernWeakenBank b,Authority a){server=s;world=w;victim=v;bank=b;authority=a;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 v){return !retired&&s!=null&&s==server&&w==world&&v==victim&&bank!=null&&authority!=null&&bank.bound(s,w);}
 private boolean live(int t){return boundTo(server,world,victim)&&server.method_3780()==t&&victim.method_37908()==world&&victim.field_13987!=null&&victim.field_13987.method_32311()==victim&&server.method_3760().method_14602(victim.method_5667())==victim;}
 private NativeSouthernWeakenBank.Attack exact(class_1282 src,int t){if(src==null||!(src.method_5529() instanceof PokemonEntity e)||src.method_5526()!=e||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
  var a=authority.current(server,world,victim,src,t);return a!=null&&a.same(a)&&a.attacker()==e&&a.victim()==victim&&a.source()==src&&a.tick()==t?a:null;}
 float beforeNativeAbsorption(class_1282 src,float stock,int t){if(busy||pending!=null){abandon();return stock;}if(!live(t)||!victim.method_5805()||!Float.isFinite(stock)||stock<=0)return stock;busy=true;
  try{var a=exact(src,t);if(a==null)return stock;var h=bank.head(a.attacker(),t);if(h==null||!authority.exact(bank,h,a,t))return stock;
   hp=victim.method_6032();abs=victim.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;
   pending=bank.debit(a,stock,t);if(pending==null)return stock;return pending.remainder();
  }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(pending==null||busy)return false;if(!live(t)){abandon();return false;}busy=true;
  try{var a=exact(src,t);float h=victim.method_6032(),post=victim.method_6067();if(a==null||!pending.attack().same(a)||!authority.exact(bank,pending.head(),a,t)||!NativeRaltsWardDebit.boundedReadback(hp,abs,h,post,pending.remainder())||(double)hp-h+(double)abs-post<=0||!bank.finish(pending,a,t)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{busy=false;pending=null;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)bank.uncertain(pending);pending=null;}}
}
