package origins.nativeproof;

import com.cobblemon.mod.common.battles.ShowdownActionRequest;
import com.cobblemon.mod.common.entity.npc.NPCBattleActor;
import com.cobblemon.mod.common.entity.npc.NPCEntity;
import java.util.List;

/** Opt-in only for the disposable native NPC experiment. Defers a real choice
 * callback; does not manufacture requests, submit commands, or set phase/flags. */
final class DeferredNativeNpcChoice extends NPCBattleActor {
    private ShowdownActionRequest notified;
    DeferredNativeNpcChoice(NPCEntity npc) { super(npc,npc.getParty(),1); }
    @Override public void onChoiceRequested() {
        var request=getRequest();
        if(request!=null && !request.getWait()) notified=request;
    }
    record Input(boolean mustChoose,boolean actionable,boolean notifiedCurrentRequest) {}
    private Input input() {
        var r=getRequest();
        return new Input(getMustChoose(),r!=null&&!r.getWait(),r!=null&&r==notified);
    }
    static boolean mayRelease(List<Input> actors) {
        return actors.size()==2 && actors.stream().anyMatch(Input::mustChoose)
            && actors.stream().allMatch(a->a.mustChoose()==a.actionable()
                && (!a.mustChoose()||a.notifiedCurrentRequest()));
    }
    static int release(DeferredNativeNpcChoice a,DeferredNativeNpcChoice b) {
        var actors=List.of(a,b);
        if(a==b||!mayRelease(actors.stream().map(DeferredNativeNpcChoice::input).toList()))return 0;
        int delivered=0;
        for(var actor:actors) {
            if(!actor.getMustChoose())continue;
            if(!actor.input().actionable()||!actor.input().notifiedCurrentRequest())
                throw new IllegalStateException("Cobblemon cleared a live peer request before its native choice");
            actor.deliverStockChoice();
            delivered++;
        }
        return delivered;
    }
    private void deliverStockChoice(){
        notified=null;
        super.onChoiceRequested();
    }
}
