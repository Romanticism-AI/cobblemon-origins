package origins.backwater;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8150;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Unregistered online-mode adapter. No global host, event registration or test credential. */
final class BackwaterNativeAuthority {
    private static final String REGION="7fcc1f561253305a9a625e765e822c21a2a774af53c73c769341521b241a32db";
    private static final String ISSUER="de4501de065ab4c841808d1918b393538615d65d9ff1cb3cecc801926bed5423";
    private static final String LEASE_PACK="232fc051b0dfa190e69f3262a2e24136999b47f052f4ae1c1b788ce133e03237";
    private static final String POLL="function origins_canonical_stormfern:private/poll";
    private static final String CAP="owbwh_cap";
    private static final String[] GATES={"owca_gate","owpa_gate","owxt_gate","owxsf_gate","owhb_gate"};
    interface Host {
        // One explicitly admitted real UUID + current session, bound to this exact dry private instance
        // and both exclusive pack members. A score, username, localhost pretext or unsigned packet is not proof.
        boolean currentPrivateSeat(class_3218 world,class_3222 player,UUID id,int issuedId,String region,String issuer,String lease);
    }
    private final Host host;
    private final Field transport,attack;
    private final Method attackTick;
    private boolean running;
    private BackwaterNativeAuthority(Host host,Field transport,Field attack,Method attackTick) {
        this.host=host;this.transport=transport;this.attack=attack;this.attackTick=attackTick;
    }
    static BackwaterNativeAuthority privateOnly(boolean enabled,Host host) throws ReflectiveOperationException {
        if(!enabled)return new BackwaterNativeAuthority(null,null,null,null);
        Objects.requireNonNull(host);
        var field=class_8609.class.getDeclaredField("field_45013");
        if(field.getType()!=class_2535.class||!field.trySetAccessible())throw new IllegalStateException("Pinned native transport absent");
        var attack=class_8150.class.getDeclaredField("field_42633");
        var tick=attack.getType().getDeclaredMethod("comp_1285");
        if(tick.getReturnType()!=long.class||!attack.trySetAccessible()||!tick.trySetAccessible())
            throw new IllegalStateException("Pinned native attack record absent");
        return new BackwaterNativeAuthority(host,field,attack,tick);
    }

    private static int score(class_3218 world,class_9015 who,String key) {
        var board=world.method_8503().method_3845();var objective=board.method_1170(key);
        if(objective==null)return Integer.MIN_VALUE;
        var row=board.method_55430(who,objective);
        return row==null?Integer.MIN_VALUE:row.method_55397();
    }

    private static boolean terrain(class_3218 w) {
        if(!w.method_8398().method_12123(1958>>4,854>>4))return false;
        if(!is(w,1958,78,"minecraft:andesite")||!is(w,1959,78,"minecraft:moss_block")
                ||!is(w,1959,79,"minecraft:fern"))return false;
        for(int y=79;y<=81;y++)if(!is(w,1958,y,"minecraft:air"))return false;
        for(int y=80;y<=81;y++)if(!is(w,1959,y,"minecraft:air"))return false;
        return true;
    }

    private static boolean is(class_3218 w,int x,int y,String expected) {
        return expected.equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y,854)).method_26204()).toString());
    }

    /** Invoke only for a real same-tick native attack observation, outside an existing command queue. */
    boolean sample(class_3218 world,class_3222 actor,class_8150 interaction) {
        if(host==null||world==null||actor==null||interaction==null||running)return false;
        try {
            var server=world.method_8503();
            if(!server.method_18854()||!server.method_3828()||!server.method_3860()||
                world!=server.method_30002()||!world.method_27983().equals(class_1937.field_25179)||
                actor.method_37908()!=world||server.method_3760().method_14602(actor.method_5667())!=actor||
                actor.field_13974.method_14257().method_8379()!=2||!actor.method_5805()||
                !actor.method_24828()||actor.method_7325()||actor.method_7337())return false;
            if(interaction.method_37908()!=world||!interaction.method_5805()||
                !interaction.method_5752().contains("owxsf.backwater")||!interaction.method_5752().contains("owxsf.node")||
                Math.abs(interaction.method_23317()-1958.83)>.04||Math.abs(interaction.method_23318()-79)>.04||
                Math.abs(interaction.method_23321()-854.5)>.04||interaction.method_49107()!=actor)return false;
            Object event=attack.get(interaction);
            if(event==null||!Long.valueOf(world.method_8510()).equals(attackTick.invoke(event)))return false;
            var connection=(class_2535)transport.get(actor.field_13987);
            if(connection==null||connection.method_10756()||!connection.method_10758())return false;
            double dx=actor.method_23317()-1958.5,dy=actor.method_23318()-79,dz=actor.method_23321()-854.5;
            double d=dx*dx+dy*dy+dz*dz;
            if(!Double.isFinite(d)||d>.65*.65||!terrain(world))return false;
            var armed=class_9015.method_55422("#armed");
            for(String gate:GATES)if(score(world,armed,gate)!=1)return false;
            if(score(world,class_9015.method_55422("#early"),"owxsf_early")!=1)return false;
            int id=score(world,actor,"owrh_id"),wear=score(world,actor,"owrh_uses2"),lv=score(world,actor,"owzp_lv");
            if(id<=0||score(world,actor,"owhb_owner")!=id||score(world,actor,"owhb_rank")!=2||
                score(world,actor,"owz_realm")!=2||score(world,actor,"owz_entry_safe")!=0||wear<1||wear>12||
                (lv!=5&&lv!=6)||!host.currentPrivateSeat(world,actor,actor.method_5667(),id,REGION,ISSUER,LEASE_PACK))return false;
            // No other score/function is exposed. The same stack's narrowly scoped
            // command checks the actual native hit actor and held owner-tagged tier-II item.
            var board=server.method_3845();var objective=board.method_1170(CAP);
            if(objective==null||score(world,actor,CAP)>0)return false;
            var scope=board.method_1180(actor,objective);
            running=true;
            try {
                scope.method_55410(id);
                server.method_3734().method_44252(server.method_3739(),POLL);
                return true; // submitted the bounded read, not an accepted harvest or a payout
            } finally {
                try {scope.method_55410(0);} finally {running=false;}
            }
        } catch(ReflectiveOperationException|RuntimeException|LinkageError rejected) {return false;}
    }
}
