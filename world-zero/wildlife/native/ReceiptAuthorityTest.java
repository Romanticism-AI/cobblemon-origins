package origins.nativeproof;

import java.time.Instant;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;

final class ReceiptAuthorityTest {
    static void expect(boolean b) { if (!b) throw new AssertionError(); }
    static UUID u(int n) { return new UUID(0,n); }
    public static void main(String[] args) {
        String run = "11111111111111111111111111111111", world = "minecraft:overworld";
        Instant now = Instant.ofEpochSecond(200);
        var binding = new GuardianEvidence.Binding(run,world,u(11),u(12),Set.of(u(1),u(2)),now.plusSeconds(30));
        var seat = new AtomicReference<>(new ReceiptAuthority.Seat(run,world,true,false,true,true));
        var live = new AtomicReference<>(binding);
        var view = new ReceiptAuthority.ServerView() {
            public Optional<GuardianEvidence.Binding> active(UUID e,UUID p) { return Optional.ofNullable(live.get()); }
            public Optional<ReceiptAuthority.Seat> currentSeat(UUID p) { return Optional.ofNullable(seat.get()); }
            public Instant now() { return now; }
            public boolean onServerThread() { return true; }
        };
        var seen=new ArrayList<String>();
        byte[] key=new byte[32];
        Arrays.fill(key,(byte)'X');
        var authority = ReceiptAuthority.forOfflineVerification(view,(b,m)->seen.add(HexFormat.of().formatHex(b)+":"+m),key);
        var proof = new GuardianEvidence.Proof("cobblemon:"+u(13),run,u(1),"guardian","native-victory",now,u(11),Set.of(u(1),u(2)));
        expect(authority.lookup(u(99),u(12)).isEmpty());
        expect(authority.lookup(u(11),u(99)).isEmpty());
        for (var no : List.of(
            new ReceiptAuthority.Seat("other",world,true,false,true,true),
            new ReceiptAuthority.Seat(run,"minecraft:the_nether",true,false,true,true),
            new ReceiptAuthority.Seat(run,world,false,false,true,true),
            new ReceiptAuthority.Seat(run,world,true,true,true,true),
            new ReceiptAuthority.Seat(run,world,true,false,false,true),
            new ReceiptAuthority.Seat(run,world,true,false,true,false))) {
            seat.set(no); authority.submit(binding,proof);
        }
        expect(seen.isEmpty());
        seat.set(new ReceiptAuthority.Seat(run,world,true,false,true,true));
        live.set(null); authority.submit(binding,proof); expect(seen.isEmpty());
        live.set(binding); authority.submit(binding,proof); expect(seen.size()==1);
        // Fake authority inputs only; this path never observes a native game.
        var solo=new GuardianEvidence.Binding(run,world,u(11),u(12),Set.of(u(1)),now.plusSeconds(30));
        var soloProof=new GuardianEvidence.Proof("cobblemon:"+u(13),run,u(1),"guardian","native-victory",now,u(11),Set.of(u(1)));
        var marks=new ArrayList<UUID>();
        int[] writes={0};
        boolean[] authentic={false}, durable={false}, revoke={false};
        var clear=ReceiptAuthority.privateCanonicalClear(view,(payload,mac)->{
            writes[0]++;
            if(revoke[0]) seat.set(null);
            return durable[0];
        },key,p->authentic[0],(victory,owner)->{
            expect(victory.equals(solo));marks.add(owner);
        });
        live.set(binding);
        clear.submit(binding,proof);
        expect(writes[0]==0); // Cannot mark a duo.
        live.set(solo);
        clear.submit(solo,soloProof);
        expect(writes[0]==0 && marks.isEmpty()); // No authenticated client, no receipt or mark.
        authentic[0]=true;
        clear.submit(solo,soloProof);
        expect(writes[0]==1 && marks.isEmpty()); // Duplicate or failed fsync.
        durable[0]=true;
        revoke[0]=true;
        clear.submit(solo,soloProof);
        expect(writes[0]==2 && marks.isEmpty()); // Seat invalid after durable I/O.
        revoke[0]=false;
        seat.set(new ReceiptAuthority.Seat(run,world,true,false,true,true));
        clear.submit(solo,soloProof);
        expect(writes[0]==3 && marks.equals(List.of(u(1))));
        System.out.println(seen.getFirst());
    }
}
