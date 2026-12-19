package io.github.jiggy4413.prisoncore.crew;

import com.github.retrooper.packetevents.PacketEvents;
import com.github.retrooper.packetevents.protocol.entity.data.EntityData;
import com.github.retrooper.packetevents.protocol.entity.data.EntityDataTypes;
import com.github.retrooper.packetevents.protocol.entity.type.EntityTypes;
import com.github.retrooper.packetevents.util.Vector3d;
import com.github.retrooper.packetevents.util.Vector3f;
import com.github.retrooper.packetevents.wrapper.PacketWrapper;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerDestroyEntities;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerEntityMetadata;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSetPassengers;
import com.github.retrooper.packetevents.wrapper.play.server.WrapperPlayServerSpawnEntity;
import io.github.jiggy4413.prisoncore.util.ClientPassengers;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.kyori.adventure.text.serializer.legacy.LegacyComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.entity.Player;

/**
 * The crew name above a player's head: a fake text display (PacketEvents) riding on the player, so it moves
 * with them in the same frame and never blocks teleports. Only other players see it, never the wearer.
 * Only loaded when the packetevents plugin is on the server.
 */
final class CrewTag {

    /** Display / text display entity data indexes (1.21.4 - 1.21.11). */
    private static final int POS_ROT_INTERPOLATION = 10;
    private static final int TRANSLATION = 11;
    private static final int BILLBOARD = 15;
    private static final int VIEW_RANGE = 17;
    private static final int TEXT = 23;
    private static final int BACKGROUND = 25;
    private static final int STYLE = 27;
    private static final byte CENTER = 3;
    private static final byte SHADOW = 0x01;

    final int entityId = Bukkit.getUnsafe().nextEntityId();
    private final UUID uuid = UUID.randomUUID();
    final Set<UUID> viewers = new HashSet<UUID>();
    String text = "";
    private final float height;
    private final int background;

    CrewTag(float height, int background) {
        this.height = height;
        this.background = background;
    }

    static boolean available() {
        try {
            return PacketEvents.getAPI() != null && PacketEvents.getAPI().isInitialized();
        } catch (Throwable t) {
            return false;
        }
    }

    /** Spawns the tag for one viewer and seats it on the wearer (with the wearer's other fake riders). */
    void show(Player wearer, Player viewer) {
        send(viewer, new WrapperPlayServerDestroyEntities(entityId));   // never two copies
        Location l = wearer.getLocation();
        send(viewer, new WrapperPlayServerSpawnEntity(entityId, Optional.of(uuid), EntityTypes.TEXT_DISPLAY,
                new Vector3d(l.getX(), l.getY(), l.getZ()), 0f, 0f, 0f, 0, Optional.<Vector3d>empty()));
        List<EntityData> data = new ArrayList<EntityData>();
        data.add(new EntityData(POS_ROT_INTERPOLATION, EntityDataTypes.INT, 1));
        // the rider sits on top of the head; lift it above the name tag
        data.add(new EntityData(TRANSLATION, EntityDataTypes.VECTOR3F, new Vector3f(0f, height, 0f)));
        data.add(new EntityData(BILLBOARD, EntityDataTypes.BYTE, CENTER));
        data.add(new EntityData(VIEW_RANGE, EntityDataTypes.FLOAT, 1f));
        data.add(new EntityData(BACKGROUND, EntityDataTypes.INT, background));
        data.add(new EntityData(STYLE, EntityDataTypes.BYTE, background == 0 ? SHADOW : (byte) 0));
        data.add(textData());
        send(viewer, new WrapperPlayServerEntityMetadata(entityId, data));
        ClientPassengers.put(wearer.getUniqueId(), "crewtag", entityId);
        send(viewer, new WrapperPlayServerSetPassengers(wearer.getEntityId(), ClientPassengers.ids(wearer.getUniqueId())));
        viewers.add(viewer.getUniqueId());
    }

    /** New text for everyone who sees the tag. */
    void update(String newText) {
        text = newText;
        List<EntityData> data = new ArrayList<EntityData>();
        data.add(textData());
        for (UUID id : viewers) {
            send(Bukkit.getPlayer(id), new WrapperPlayServerEntityMetadata(entityId, data));
        }
    }

    void hide(Player viewer) {
        viewers.remove(viewer.getUniqueId());
        send(viewer, new WrapperPlayServerDestroyEntities(entityId));
    }

    void hideAll(UUID wearer) {
        for (UUID id : new ArrayList<UUID>(viewers)) {
            Player v = Bukkit.getPlayer(id);
            if (v != null) {
                send(v, new WrapperPlayServerDestroyEntities(entityId));
            }
        }
        viewers.clear();
        ClientPassengers.remove(wearer, "crewtag");
    }

    private EntityData textData() {
        return new EntityData(TEXT, EntityDataTypes.ADV_COMPONENT, LegacyComponentSerializer.legacySection().deserialize(text));
    }

    private static void send(Player viewer, PacketWrapper<?> packet) {
        if (viewer != null && viewer.isOnline()) {
            PacketEvents.getAPI().getPlayerManager().sendPacket(viewer, packet);
        }
    }
}
