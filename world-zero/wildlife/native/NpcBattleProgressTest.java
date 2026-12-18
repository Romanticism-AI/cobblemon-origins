package origins.nativeproof;

import java.util.List;

public final class NpcBattleProgressTest {
    public static void main(String[] args) {
        var messages=List.of("update\n|start\n|switch|p1a: Charmander\n|switch|p2a: Bulbasaur\n|turn|1",
            "sideupdate\np1\n|request|{}", "sideupdate\np2\n|request|{}", "sideupdate\np2\n|error|[Invalid choice]",
            "update\n|move|p1a: Charmander|Ember\n|-damage|p2a: Bulbasaur|0 fnt\n|faint|p2a: Bulbasaur\n|win|first");
        var r=NpcBattleProgress.summarize(messages);
        if(r.frames()!=5||r.start()!=1||r.sideRequest1()!=1||r.sideRequest2()!=1||r.switches()!=2||
           r.turns()!=1||r.moves()!=1||r.damage()!=1||r.faint()!=1||r.win()!=1||r.errors()!=1||
           r.lastTokens().size()!=8||NpcBattleProgress.summarize(List.of()).frames()!=0||
           NpcBattleProgress.checkpoint(1199)||!NpcBattleProgress.checkpoint(1200)) {
            throw new AssertionError(r);
        }
        var direction=NpcBattleProgress.actions(List.of(">p1 move 1",">p2 move 2"),List.of(
            "sideupdate\np1\n|error|[Invalid choice] Can't choose for Team Preview: You're not in a Team Preview phase"));
        if(direction.p1()!=1||direction.p2()!=1||!direction.errorCategories().equals(List.of("PREVIEW_NOT_ACTIVE"))) {
            throw new AssertionError(direction);
        }
        var early=new DeferredNativeNpcChoice.Input(false,true,true);
        var ready=new DeferredNativeNpcChoice.Input(true,true,true);
        var missing=new DeferredNativeNpcChoice.Input(true,true,false);
        var waiting=new DeferredNativeNpcChoice.Input(false,false,false);
        if(DeferredNativeNpcChoice.mayRelease(List.of(early,early))||
            DeferredNativeNpcChoice.mayRelease(List.of(ready,early))||
            DeferredNativeNpcChoice.mayRelease(List.of(ready,missing))||
            !DeferredNativeNpcChoice.mayRelease(List.of(ready,ready))||
            !DeferredNativeNpcChoice.mayRelease(List.of(ready,waiting)))throw new AssertionError("native choice barrier");
        var clean=messages.stream().filter(frame->!frame.contains("|error|")).toList();
        var valid=NpcBattleProgress.summarize(clean);
        var two=NpcBattleProgress.actions(List.of(">p1 move 1",">p2 move 2"),clean);
        var one=NpcBattleProgress.actions(List.of(">p1 move 1"),clean);
        var noFaint=NpcBattleProgress.summarize(clean.stream().map(frame->frame.replace("|faint|","|other|")).toList());
        if(!NpcBattleProgress.qualifiedStockEnd(valid,two,54,0)
            ||NpcBattleProgress.qualifiedStockEnd(valid,two,0,0)
            ||NpcBattleProgress.qualifiedStockEnd(valid,two,54,1)
            ||NpcBattleProgress.qualifiedStockEnd(valid,one,54,0)
            ||NpcBattleProgress.qualifiedStockEnd(noFaint,two,54,0)
            ||NpcBattleProgress.qualifiedStockEnd(r,NpcBattleProgress.actions(List.of(">p1 move 1",">p2 move 2"),messages),54,0))
            throw new AssertionError("callback-only, single choice, invalid frame or unfainted must fail");
        // Only a parser unit with literal fixture records; no native callbacks or outcomes.
        System.out.println("Private NPC progress observation parser/count bounds PASS");
    }
}
