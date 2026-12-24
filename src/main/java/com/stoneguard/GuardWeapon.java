package com.stoneguard;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import yesman.epicfight.api.animation.LivingMotions;
import yesman.epicfight.api.forgeevent.WeaponCapabilityPresetRegistryEvent;
import yesman.epicfight.gameasset.Animations;
import yesman.epicfight.gameasset.ColliderPreset;
import yesman.epicfight.gameasset.EpicFightSounds;
import yesman.epicfight.particle.EpicFightParticles;
import yesman.epicfight.world.capabilities.item.CapabilityItem;
import yesman.epicfight.world.capabilities.item.WeaponCapability;

/** The "stoneguard:guard_spear" weapon type used by the item's datapack file. */
public final class GuardWeapon {
    public static void register(WeaponCapabilityPresetRegistryEvent event) {
        event.getTypeEntry().put(ResourceLocation.fromNamespaceAndPath(StoneGuard.MODID, "guard_spear"), GuardWeapon::create);
    }

    @SuppressWarnings("unchecked")
    private static CapabilityItem.Builder create(Item item) {
        return WeaponCapability.builder()
                .category(CapabilityItem.WeaponCategories.SPEAR)
                .styleProvider(patch -> CapabilityItem.Styles.TWO_HAND)
                .collider(ColliderPreset.SPEAR)
                .swingSound(EpicFightSounds.WHOOSH_ROD.get())
                .hitSound(EpicFightSounds.BLADE_HIT.get())
                .hitParticle(EpicFightParticles.HIT_BLADE.get())
                .canBePlacedOffhand(false)
                // the last two entries are always the dash and the air attack
                .newStyleCombo(CapabilityItem.Styles.TWO_HAND,
                        GuardAnimations.AUTO1, GuardAnimations.AUTO2, GuardAnimations.AUTO3,
                        GuardAnimations.AUTO4, GuardAnimations.AUTO5,
                        GuardAnimations.DASH, GuardAnimations.AIR)
                .livingMotionModifier(CapabilityItem.Styles.TWO_HAND, LivingMotions.IDLE, GuardAnimations.HOLD)
                .livingMotionModifier(CapabilityItem.Styles.TWO_HAND, LivingMotions.WALK, Animations.BIPED_WALK_SPEAR)
                .livingMotionModifier(CapabilityItem.Styles.TWO_HAND, LivingMotions.CHASE, Animations.BIPED_WALK_SPEAR)
                .livingMotionModifier(CapabilityItem.Styles.TWO_HAND, LivingMotions.RUN, Animations.BIPED_RUN_SPEAR)
                .livingMotionModifier(CapabilityItem.Styles.TWO_HAND, LivingMotions.BLOCK, Animations.SPEAR_GUARD);
    }

    private GuardWeapon() {}
}
