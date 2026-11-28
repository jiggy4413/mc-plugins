package io.github.jiggy4413.prisoncore.cosmetics;

import com.github.retrooper.packetevents.PacketEvents;
import com.github.retrooper.packetevents.event.PacketListenerAbstract;
import com.github.retrooper.packetevents.event.PacketListenerPriority;
import com.github.retrooper.packetevents.event.PacketReceiveEvent;
import com.github.retrooper.packetevents.wrapper.play.client.WrapperPlayClientPlayerFlying;
import org.bukkit.entity.Player;

/**
 * Turns a wearer's back bling on their own screen the moment their turn reaches the server (on the network
 * thread), instead of waiting for the next server tick. Their game turns their body instantly, so this
 * shortens the moment where their own back bling trails behind on a fast turn. Other players' views are
 * untouched (they already see body and back bling move together).
 */
final class FastTurn extends PacketListenerAbstract {

    private final Cosmetics cosmetics;

    FastTurn(Cosmetics cosmetics) {
        super(PacketListenerPriority.MONITOR);
        this.cosmetics = cosmetics;
    }

    @Override
    public void onPacketReceive(PacketReceiveEvent event) {
        if (!WrapperPlayClientPlayerFlying.isFlying(event.getPacketType())) {
            return;
        }
        WrapperPlayClientPlayerFlying flying = new WrapperPlayClientPlayerFlying(event);
        if (!flying.hasRotationChanged()) {
            return;
        }
        Object who = event.getPlayer();
        if (who instanceof Player) {
            cosmetics.fastTurn((Player) who, flying.getLocation().getYaw());
        }
    }

    void register() {
        PacketEvents.getAPI().getEventManager().registerListener(this);
    }

    void unregister() {
        PacketEvents.getAPI().getEventManager().unregisterListener(this);
    }
}
