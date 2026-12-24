package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.pokeball.ThrownPokeballHitEvent;
import com.cobblemon.mod.common.api.events.pokeball.PokeBallCaptureCalculatedEvent;
import com.cobblemon.mod.common.api.events.pokemon.PokemonCapturedEvent;
import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.status.Statuses;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.util.*;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Released stock Poké Ball item, native world projectile collision, stock
 * capture calculator/event and actual primary store save. Isolated registered
 * GameTest player is NOT authenticated and has NO ORIGINS seat/paid credits. */
@SuppressWarnings("removal")
public final class OriginsNativeStockCaptureGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=1800)
 public void rattataStockCaptureAndPrimarySave(class_4516 c){probe(c,false);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=300)
 public void stockUncatchableDeniesActualProjectile(class_4516 c){probe(c,true);}
 private static void probe(class_4516 c,boolean blocked){
  var w=c.method_35943();var f=c.method_36052(new class_2338(2,2,2));int x=f.method_10263(),y=f.method_10264(),z=f.method_10260();
  var floor=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:andesite")).orElseThrow().method_9564();
  for(int a=x-4;a<=x+5;a++)for(int b=z-4;b<=z+5;b++)w.method_8652(new class_2338(a,y-1,b),floor,3);
  var props=new PokemonProperties();props.setSpecies("cobblemon:rattata");props.setLevel(1);props.setAlpha(false);props.setShiny(false);props.setOriginalTrainerType(OriginalTrainerType.NONE);
  var e=props.createEntity(w,null);var m=e.getPokemon();e.method_5977(true);e.method_5814(x+.5,y,z+3.0);
  m.setCurrentHealth(1);m.applyStatus(Statuses.SLEEP);
  if(blocked)UncatchableProperty.INSTANCE.uncatchable().apply(e);
  c.method_46226(UncatchableProperty.INSTANCE.isCatchable(e)!=blocked&&w.method_18768(e)&&m.getOwnerUUID()==null&&m.getCurrentHealth()==1,"Actual stock fixture wild/catchable state");
  c.method_36003(8,()->{
   var p=c.method_51891();p.method_7336(class_1934.field_9215);p.method_5814(x+.5,y,z+.5);p.method_36456(0);p.method_36457(25);
   c.method_46226(w.method_8503().method_3760().method_14602(p.method_5667())==p,"Actual registered mock stock player absent");
   var sm=Cobblemon.INSTANCE.getStorage();var party=sm.getParty(p);var pc=sm.getPC(p);c.method_46226(party.occupied()==0,"Unexpected existing captured party stock");
   var item=class_7923.field_41178.method_17966(class_2960.method_60654("cobblemon:poke_ball")).orElseThrow();c.method_46226(item instanceof PokeBallItem,"Actual stock Poké Ball item");
   p.method_31548().field_7545=0;var stack=new class_1799(item,2);p.method_31548().method_5447(0,stack);
   var held=new EmptyPokeBallEntity[1];var events=new int[3];var success=new boolean[1];var subs=new ArrayList<ObservableSubscription<?>>();
   subs.add(CobblemonEvents.THROWN_POKEBALL_HIT.subscribe((Consumer<ThrownPokeballHitEvent>)a->{if(a.getPokemon()==e&&a.getPokeBall()==held[0])events[0]++;}));
   subs.add(CobblemonEvents.POKE_BALL_CAPTURE_CALCULATED.subscribe((Consumer<PokeBallCaptureCalculatedEvent>)a->{if(a.getPokemonEntity()==e&&a.getPokeBallEntity()==held[0]&&a.getThrower()==p){events[1]++;success[0]=a.getCaptureResult().isSuccessfulCapture();System.out.println("ORIGINS_STOCK_CAPTURE_CALC "+a.getCaptureResult());}}));
   subs.add(CobblemonEvents.POKEMON_CAPTURED.subscribe((Consumer<PokemonCapturedEvent>)a->{if(a.getPlayer()==p&&a.getPokeBallEntity()==held[0]&&a.getPokemon()==m)events[2]++;}));
   ((PokeBallItem)item).method_7836(w,p,class_1268.field_5808);
   var balls=w.method_8390(EmptyPokeBallEntity.class,new class_238(x-3,y-2,z-3,x+4,y+5,z+6),b->b.method_24921()==p);
   c.method_46226(balls.size()==1&&p.method_31548().method_5438(0)==stack&&stack.method_7947()==1,"Stock genuine item use one count/actual projectile");
   held[0]=balls.getFirst();var b=held[0];var target=new class_243(e.method_23317(),e.method_23318()+e.method_17682()/2,e.method_23321());
   // Test-only deterministic aim of the genuinely spawned stock projectile;
   // actual world collision/capture callbacks, calculator, RNG and store
   // mutation are still released native code. No reflected hit or fake event.
   b.method_18799(target.method_1020(b.method_19538()).method_1029().method_1021(.8));
   long began=c.method_36045();boolean[] finished={false};Runnable poll=()->{
    if(finished[0])return;
    try{
     if(blocked){
      if(c.method_36045()-began<80)return;
      c.method_46226(events[0]==0&&events[1]==0&&events[2]==0&&m.getOwnerUUID()==null&&party.occupied()==0&&e.method_5805(),"Native uncatchable original incorrectly captured");
      finished[0]=true;System.out.println("ORIGINS_STOCK_UNCATCHABLE PASS noHitEvent=true noCapture=true noOwnership=true");for(var s:subs)s.unsubscribe();e.method_31472();w.method_8503().method_3760().method_14611(p);c.method_36036();return;
     }
     if(events[2]==0||!b.getCaptureFuture().isDone()||e.method_5805()){
      c.method_46226(c.method_36045()-began<1400,"Actual stock capture callback not observed: "+Arrays.toString(events)+" future="+b.getCaptureFuture().isDone());
      try{Thread.sleep(5);}catch(InterruptedException denied){Thread.currentThread().interrupt();throw new IllegalStateException(denied);}return;
     }
     c.method_46226(events[0]==1&&events[1]==1&&events[2]==1&&success[0]&&b.getCaptureFuture().isDone()&&Boolean.TRUE.equals(b.getCaptureFuture().getNow(false)),"Stock exact successful capture callback order/identity");
     c.method_46226(party.occupied()==1&&party.get(0)==m&&m.getOwnerUUID().equals(p.method_5667())&&m.getOriginalTrainerType()==OriginalTrainerType.PLAYER&&m.getOriginalTrainer().equals(p.method_5667().toString())&&m.getStoreCoordinates().get()!=null&&!m.isUncatchable(),"Actual stock captured original party ownership and identity");
     c.method_46226(w.method_14190(e.method_5667())==null||!e.method_5805(),"Stock captured wild still loaded");
     var stores=NativeOwnedStorageWitness.cached(sm,p.method_5667());c.method_46226(stores!=null&&stores.party()==party&&stores.pc()==pc,"Exact native primary party/PC cache");
     var factory=(FileBackedPokemonStoreFactory<?>)stores.factory();factory.save(party,w.method_30349());factory.save(pc,w.method_30349());w.method_14176(null,true,false);
     finished[0]=true;System.out.println("ORIGINS_STOCK_CAPTURE_SAVED "+p.method_5667()+" "+m.getUuid()+" "+e.method_5667()+" "+b.method_5667()+" "+m.getSpecies().getResourceIdentifier()+" "+m.getLevel());
     for(var s:subs)s.unsubscribe();c.method_36036();
    }catch(ReflectiveOperationException denied){throw new IllegalStateException("stock native save witness",denied);}
   };for(int offset=1;offset<=(blocked?90:1450);offset++)c.method_36003(offset,poll);
  });
 }
}
