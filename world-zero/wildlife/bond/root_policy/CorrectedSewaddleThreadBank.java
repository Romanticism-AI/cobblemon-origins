package origins.partybond.root;

import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;

/** One target-wide F055 slot; normal native return retires exactly one hit. No automatic application. */
final class CorrectedSewaddleThreadBank {
 record Head(NativeCorrectedSewaddleThreadGuard caster,NativeCorrectedSewaddleThreadGuard.Scope scope,NativeCorrectedSewaddleThreadGuard.Recipient target,Object cue,int expires){}
 record Hit(UUID id,Object operation,class_3222 recipient,PokemonEntity source,int tick){
  boolean same(Hit x){return x!=null&&id!=null&&id.equals(x.id)&&operation!=null&&operation==x.operation&&recipient==x.recipient&&source==x.source&&tick==x.tick;}
 }
 record Debit(Head head,Hit hit,float remainder){}
 private static final class Entry{Head head;Debit pending;Entry(Head h){head=h;}}
 private final MinecraftServer server;private final class_3218 world;private final Map<UUID,Entry> entries=new HashMap<>();
 private final Set<UUID> hits=new HashSet<>();private final Set<Object> operations=Collections.newSetFromMap(new IdentityHashMap<>());
 private boolean closed,busy;
 CorrectedSewaddleThreadBank(boolean on,MinecraftServer s,class_3218 w){if(on&&(s==null||w==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("exact native F055 bank");server=on?s:null;world=on?w:null;closed=!on;}
 private boolean live(int t){return !closed&&!busy&&server!=null&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-160;}
 boolean boundTo(MinecraftServer s,class_3218 w){return !closed&&s!=null&&s==server&&w==world;}
 private boolean exact(Head h,int t){return h!=null&&h.caster!=null&&h.scope!=null&&h.target!=null&&h.target.original()!=null&&h.cue!=null&&t<h.expires&&h.caster.retained(this,h,t);}
 private void sweep(int t){entries.values().removeIf(e->!exact(e.head,t)||e.pending!=null&&e.pending.hit.tick<t);}
 boolean available(class_3222 target,int t){if(!live(t)||target==null)return false;busy=true;try{sweep(t);return entries.size()<4096&&!entries.containsKey(target.method_5667());}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 Head install(NativeCorrectedSewaddleThreadGuard c,NativeCorrectedSewaddleThreadGuard.Scope scope,NativeCorrectedSewaddleThreadGuard.Recipient target,Object cue,int t){
  if(!live(t)||c==null||target==null||target.original()==null)return null;busy=true;
  try{sweep(t);var h=new Head(c,scope,target,cue,t+80);var id=target.original().method_5667();if(!exact(h,t)||entries.size()>=4096||entries.containsKey(id))return null;entries.put(id,new Entry(h));return h;}
  catch(RuntimeException|LinkageError ex){close();return null;}finally{busy=false;}}
 static float reduced(float stock,float maxHP){if(!Float.isFinite(stock)||stock<=0||!Float.isFinite(maxHP)||maxHP<=0)return stock;double v=(double)stock-Math.min((double)stock*.22d,(double)maxHP*.07d);float out=(float)v;if(out<v)out=Math.nextUp(out);return out<stock?out:stock;}
 Debit debit(Hit hit,float stock,float maxHP,int t){
  if(!live(t)||hit==null||hit.tick!=t||hit.id==null||hit.id.equals(new UUID(0,0))||hit.operation==null||hit.recipient==null||hit.source==null)return null;
  busy=true;try{sweep(t);var e=entries.get(hit.recipient.method_5667());if(e==null||e.pending!=null||e.head.target.original()!=hit.recipient||hits.size()>=65536||operations.size()>=65536||hits.contains(hit.id)||operations.contains(hit.operation))return null;
   float out=reduced(stock,maxHP);if(out>=stock)return null;hits.add(hit.id);operations.add(hit.operation);return e.pending=new Debit(e.head,hit,out);
  }catch(RuntimeException|LinkageError ex){close();return null;}finally{busy=false;}}
 boolean finish(Debit debit,Hit hit,int t){if(!live(t)||debit==null||hit==null)return false;busy=true;try{var e=entries.get(debit.hit.recipient.method_5667());if(e==null||e.pending!=debit)return false;entries.remove(debit.hit.recipient.method_5667());return debit.hit.same(hit)&&e.head==debit.head&&exact(e.head,t);}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 void abandon(Debit debit){if(debit!=null&&server!=null&&server.method_18854()){var e=entries.get(debit.hit.recipient.method_5667());if(e!=null&&e.pending==debit)entries.remove(debit.hit.recipient.method_5667());}}
 void retire(NativeCorrectedSewaddleThreadGuard caster){if(server!=null&&server.method_18854())entries.values().removeIf(e->e.head.caster==caster);}
 void close(){closed=true;entries.clear();}
}
