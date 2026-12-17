package origins.qa.lifecycle;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.SecureRandom;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Journal payload drafts only, not signed records, not proof of gameplay. */
final class PrivateLifecycle {
    record Facts(boolean privateConfig,boolean dedicatedOnline,boolean effectiveSecure,boolean noOwnerFallback,
                 boolean tcpLoopback,boolean open,boolean encrypted,boolean local,
                 boolean reallyWhitelisted,boolean operator,boolean rostered) {
        boolean eligible() {
            return privateConfig && dedicatedOnline && effectiveSecure && noOwnerFallback && tcpLoopback
                && open && encrypted && !local && reallyWhitelisted && !operator && rostered;
        }
    }
    record Event(long tick,String type,Map<String,Object> payload) {}
    @FunctionalInterface interface Sink { void observe(Event event); }
    record Seat(String actor,String session) {}
    private final IdentityHashMap<Object,Seat> byChannel=new IdentityHashMap<>();
    private final Set<String> sessions=new HashSet<>();
    private final Set<String> activeActors=new HashSet<>();
    private final byte[] pseudonymKey;
    private final UUID run;
    private final Sink sink;
    private final SecureRandom random=new SecureRandom();
    private long seenTick=-1;
    private boolean invalid;
    PrivateLifecycle(UUID run,byte[] key,Sink sink) {
        if(run==null || run.equals(new UUID(0,0)) || key==null || key.length!=32 || sink==null
            || java.util.Arrays.equals(key,new byte[32])) throw new IllegalArgumentException("private scoped key required");
        this.run=run; this.pseudonymKey=key.clone(); this.sink=sink;
    }
    synchronized boolean join(Object channel,UUID player,long now,Facts facts) {
        if(invalid || channel==null || player==null || player.equals(new UUID(0,0)) || facts==null || !facts.eligible()
            || byChannel.containsKey(channel) || byChannel.size()>=4 || sessions.size()>=64 || now<0 || now<seenTick) return false;
        String actor=pseudonym(player);
        if(activeActors.contains(actor)) return false;
        var randomSession=new byte[16];
        random.nextBytes(randomSession);
        String session=HexFormat.of().formatHex(randomSession);
        if(!sessions.add(session)) { invalidate(); return false; }
        try {
            sink.observe(new Event(now,"join",Map.of("actor",actor,"session",session,
                "mojang_verified",true,"transport","network","operator",false)));
        } catch(RuntimeException failure) { invalidate(); return false; }
        byChannel.put(channel,new Seat(actor,session));
        activeActors.add(actor);
        seenTick=now;
        return true;
    }
    synchronized boolean leave(Object channel,long now) {
        if(invalid || now<0 || now<seenTick) return false;
        var joined=byChannel.remove(channel);
        if(joined==null) return false;
        activeActors.remove(joined.actor);
        try {
            sink.observe(new Event(now,"leave",Map.of("actor",joined.actor,"session",joined.session)));
        } catch(RuntimeException failure) { invalidate(); return false; }
        seenTick=now;
        return true;
    }
    synchronized Seat current(Object exactChannel) {
        return invalid || exactChannel==null?null:byChannel.get(exactChannel);
    }
    synchronized void invalidate() {
        invalid=true;
        byChannel.clear();
        activeActors.clear();
        java.util.Arrays.fill(pseudonymKey,(byte)0);
    }
    private String pseudonym(UUID user) {
        try {
            var mac=Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(pseudonymKey,"HmacSHA256"));
            mac.update("origins/private-player-pseudonym/1\0".getBytes(StandardCharsets.US_ASCII));
            var input=ByteBuffer.allocate(32).putLong(run.getMostSignificantBits()).putLong(run.getLeastSignificantBits())
                .putLong(user.getMostSignificantBits()).putLong(user.getLeastSignificantBits());
            return HexFormat.of().formatHex(mac.doFinal(input.array()),0,16);
        } catch(GeneralSecurityException unexpected) { throw new IllegalStateException("pseudonym unavailable"); }
    }
}
