package origins.visual;

import com.google.gson.Gson;
import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.block.Blocks;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.CloudRenderMode;
import net.minecraft.client.option.GraphicsMode;
import net.minecraft.client.option.ParticlesMode;
import net.minecraft.client.option.Perspective;
import net.minecraft.client.util.ScreenshotRecorder;
import net.minecraft.util.WorldSavePath;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.MathHelper;
import org.lwjgl.opengl.GL11;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.Set;
import java.util.concurrent.TimeUnit;

/** Optional test mod, restricted to a staged disposable local world. No commands or network API. */
public final class GantryCapture implements ClientModInitializer {
    private static final String WORLD = "ORIGINS-Visual-QA";
    private static final int WIDTH = 1280, HEIGHT = 720;
    private static final double X = -987.5, Y = 95, Z = 625.5;
    private static final float PITCH = 9;
    private static final float[] YAWS = {-90, 90};
    private static final String[] FILES = {"gantry-east.png", "gantry-west.png"};
    private final Map<String,Object> frames = new LinkedHashMap<>();
    private String revision, sourceDigest, renderer;
    private Path run, results;
    private long deadline;
    private boolean stopped, sent;
    private int shot, ready;

    @Override public void onInitializeClient() {
        if (!"true".equals(System.getProperty("origins.visual.owned"))) return;
        var client = MinecraftClient.getInstance();
        try {
            run = client.runDirectory.toPath().toRealPath();
            var marker = run.resolve("origins-visual-source.properties");
            if (!Files.isRegularFile(marker, LinkOption.NOFOLLOW_LINKS) || Files.size(marker) > 256) {
                throw new IOException("missing disposable staging marker");
            }
            Properties source = new Properties();
            try (var in = Files.newInputStream(marker)) { source.load(in); }
            revision = source.getProperty("revision", "");
            sourceDigest = source.getProperty("terrainArchiveSha256", "");
            if (!revision.matches("[0-9a-f]{40}") || !sourceDigest.matches("[0-9a-f]{64}")
                || !Files.isDirectory(run.resolve("saves").resolve(WORLD), LinkOption.NOFOLLOW_LINKS)) {
                throw new IOException("invalid staged world provenance");
            }
            results = Files.createDirectory(run.resolve("capture-results"));
            deadline = System.nanoTime() + TimeUnit.MINUTES.toNanos(2);
            ClientTickEvents.END_CLIENT_TICK.register(this::tick);
            WorldRenderEvents.END.register(ctx -> frame(client));
        } catch (Exception e) {
            fail(client, e.toString());
        }
    }

    private boolean allowed(MinecraftClient client) throws IOException {
        var server = client.getServer();
        return server != null && !server.isRemote()
            && server.getSavePath(WorldSavePath.ROOT).toRealPath().equals(run.resolve("saves").resolve(WORLD).toRealPath());
    }

    private void tick(MinecraftClient c) {
        if (stopped) return;
        if (System.nanoTime() > deadline) { fail(c, "timed out before exact world, pose or rendered frames"); return; }
        if (c.player == null || c.world == null || c.currentScreen != null || sent) return;
        try {
            if (!allowed(c)) { fail(c, "not the owned local no-LAN save"); return; }
            c.options.hudHidden = true;
            c.options.setPerspective(Perspective.FIRST_PERSON);
            c.options.getFov().setValue(70);
            c.options.getViewDistance().setValue(6);
            c.options.getCloudRenderMode().setValue(CloudRenderMode.OFF);
            c.options.getParticles().setValue(ParticlesMode.MINIMAL);
            c.options.getGraphicsMode().setValue(GraphicsMode.FAST);
            final var server = c.getServer();
            final var playerId = c.player.getUuid();
            final float yaw = YAWS[shot];
            sent = true;
            server.execute(() -> {
                var p = server.getPlayerManager().getPlayer(playerId);
                if (p == null || server.isRemote()) return;
                var world = server.getOverworld();
                world.setTimeOfDay(6000);
                world.setWeather(0,0,false,false);
                p.teleport(world,X,Y,Z,Set.of(),yaw,PITCH);
            });
        } catch (Exception e) { fail(c,e.toString()); }
    }

    private boolean witnesses(MinecraftClient c) {
        for (int x=-988;x<=-983;x++) {
            var p = new BlockPos(x,94,625);
            if (!c.world.getBlockState(p).isOf(Blocks.CALCITE)
                || !c.world.getBlockState(p.up()).isOf(Blocks.AIR)
                || !c.world.getBlockState(p.up(2)).isOf(Blocks.AIR)
                || !c.worldRenderer.isRenderingReady(p)) return false;
        }
        return true;
    }

    private void frame(MinecraftClient c) {
        if (stopped || !sent || c.player==null || c.world==null || c.currentScreen!=null) return;
        try {
            if (!allowed(c)) { fail(c,"save changed during capture"); return; }
            var p=c.player;
            if (Math.abs(p.getX()-X)>.08 || Math.abs(p.getY()-Y)>.08 || Math.abs(p.getZ()-Z)>.08
                || Math.abs(MathHelper.wrapDegrees(p.getYaw()-YAWS[shot]))>.10 || Math.abs(p.getPitch()-PITCH)>.10
                || !p.isOnGround() || !c.worldRenderer.isTerrainRenderComplete() || !witnesses(c)) {
                ready=0;
                return;
            }
            if (++ready<10) return;
            RenderSystem.assertOnRenderThread();
            renderer=GL11.glGetString(GL11.GL_RENDERER);
            if (renderer==null || !renderer.toLowerCase(java.util.Locale.ROOT).contains("llvmpipe")) {
                fail(c,"unexpected renderer"); return;
            }
            Path png=results.resolve(FILES[shot]);
            try(var image=ScreenshotRecorder.takeScreenshot(c.getFramebuffer())) {
                if(image.getWidth()!=WIDTH || image.getHeight()!=HEIGHT) { fail(c,"unexpected framebuffer"); return; }
                image.writeTo(png);
            }
            frames.put(FILES[shot], Map.of("camera",List.of(p.getX(),p.getY(),p.getZ(),p.getYaw(),p.getPitch()),
                "width",WIDTH,"height",HEIGHT,"sixCalciteFloors",true,"twelveClearCells",true,
                "readyAfterRenderedFrames",ready,"sha256",HexFormat.of().formatHex(
                    MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(png)))));
            if (++shot==FILES.length) {
                var proof=Map.of("schema","origins/client-visual-capture/1","revision",revision,
                    "terrainArchiveSha256",sourceDigest,"minecraft","1.21.1","worldMode","local-integrated-no-lan",
                    "activeHud",false,"renderer",renderer,"frames",frames);
                Files.writeString(results.resolve("capture.json"),new Gson().toJson(proof),StandardOpenOption.CREATE_NEW);
                stopped=true;
                c.scheduleStop();
            } else { sent=false;ready=0; }
        } catch (Exception e) { fail(c,e.toString()); }
    }

    private void fail(MinecraftClient c,String detail) {
        stopped=true;
        System.getLogger("ORIGINS visual QA").log(System.Logger.Level.ERROR,detail);
        c.scheduleStop();
    }
}
