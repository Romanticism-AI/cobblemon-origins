package origins.qa.lifecycle;

import java.util.Objects;
import java.util.Optional;
import java.util.OptionalInt;

/** Pure snapshot scope. A point-in-time state, never a stage/result or an intent. */
final class ArrivalClassSnapshot {
    enum Window { ARCHIVE_UNBOUND, HOME_ARRIVAL_PROTECTED, HOME_CLASS_COURT }
    enum Realm {
        ARCHIVE(0,-90,76,-101), ARTICUNO(1,-1176,116,-502),
        ZAPDOS(2,672,79,290), MOLTRES(3,-896,104,673);
        final int code,x,y,z;
        Realm(int code,int x,int y,int z){ this.code=code; this.x=x; this.y=y; this.z=z; }
    }
    record Scope(Window window,Realm realm) {
        Scope { Objects.requireNonNull(window); Objects.requireNonNull(realm); }
    }
    record Feet(double x,double y,double z) {
        boolean near(Realm p,double limit) {
            if(!Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z)) return false;
            double dx=x-(p.x+.5),dy=y-(p.y+.5),dz=z-(p.z+.5);
            return dx*dx+dy*dy+dz*dz<=limit*limit;
        }
    }
    /** Host supplies only preexisting run-scoped pseudonyms for this authenticated session. */
    record Session(String actor,String session) {
        Session {
            if(actor==null || session==null || !actor.matches("[0-9a-f]{32}") || !session.matches("[0-9a-f]{32}"))
                throw new IllegalArgumentException("private session pseudonyms required");
        }
    }
    record Scores(OptionalInt realm,OptionalInt protection,OptionalInt classHome,OptionalInt role,
                  OptionalInt level,OptionalInt slot1,OptionalInt arrivalArmed,OptionalInt classArmed) {
        Scores {
            Objects.requireNonNull(realm);Objects.requireNonNull(protection);Objects.requireNonNull(classHome);
            Objects.requireNonNull(role);Objects.requireNonNull(level);Objects.requireNonNull(slot1);
            Objects.requireNonNull(arrivalArmed);Objects.requireNonNull(classArmed);
        }
    }
    record Frame(Object server,Object world,Object player,Object playHandler,int tick,long worldTime,
                 Session session,Feet feet,boolean eligible) {
        boolean same(Frame f) {
            return f!=null && server!=null && world!=null && player!=null && playHandler!=null && session!=null
                && feet!=null && eligible && f.eligible && server==f.server && world==f.world && player==f.player
                && playHandler==f.playHandler && tick>=0 && tick==f.tick && worldTime>=0 && worldTime==f.worldTime
                && session.equals(f.session) && feet.equals(f.feet);
        }
    }
    record Snapshot(Scope scope,Session session,int elapsedTick,long worldTime,Feet feet,Scores scores) {}
    private ArrivalClassSnapshot() {}
    static Optional<Snapshot> sample(Scope scope,int expectedElapsedTick,Frame before,Scores scores,Frame after) {
        if(scope==null || before==null || scores==null || !before.same(after) || before.tick!=expectedElapsedTick)
            return Optional.empty();
        var region=scores.realm.orElse(-1);
        var protection=scores.protection.orElse(-1);
        if(region!=scope.realm.code || scores.arrivalArmed.orElse(-1)!=1 || protection<0 || protection>80)
            return Optional.empty();
        if(!valid(scores.classHome,0,3) || !valid(scores.role,0,6) || !valid(scores.level,0,10) || !valid(scores.slot1,0,1))
            return Optional.empty();
        // Missing canonical values are retained as missing, never guessed as zero.
        boolean ok=switch(scope.window) {
            case ARCHIVE_UNBOUND -> scope.realm==Realm.ARCHIVE && protection==0 && before.feet.near(scope.realm,6.1)
                && scores.classHome.orElse(0)==0 && scores.role.orElse(0)==0;
            case HOME_ARRIVAL_PROTECTED -> scope.realm!=Realm.ARCHIVE && protection>0 && before.feet.near(scope.realm,1.65);
            case HOME_CLASS_COURT -> scope.realm!=Realm.ARCHIVE && protection==0 && before.feet.near(scope.realm,2.1)
                && scores.classArmed.orElse(-1)==1 && (scores.classHome.orElse(0)==0 || scores.classHome.getAsInt()==region);
        };
        return ok?Optional.of(new Snapshot(scope,before.session,before.tick,before.worldTime,before.feet,scores)):Optional.empty();
    }
    private static boolean valid(OptionalInt value,int low,int high) {
        return value.isEmpty() || value.getAsInt()>=low && value.getAsInt()<=high;
    }
}
