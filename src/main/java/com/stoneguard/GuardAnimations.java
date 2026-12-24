package com.stoneguard;

import yesman.epicfight.api.animation.AnimationManager.AnimationAccessor;
import yesman.epicfight.api.animation.AnimationManager.AnimationBuilder;
import yesman.epicfight.api.animation.AnimationManager.AnimationRegistryEvent;
import yesman.epicfight.api.animation.property.AnimationProperty.AttackPhaseProperty;
import yesman.epicfight.api.animation.types.AirSlashAnimation;
import yesman.epicfight.api.animation.types.AttackAnimation.Phase;
import yesman.epicfight.api.animation.types.BasicAttackAnimation;
import yesman.epicfight.api.animation.types.DashAttackAnimation;
import yesman.epicfight.api.animation.types.StaticAnimation;
import yesman.epicfight.api.utils.math.ValueModifier;
import yesman.epicfight.gameasset.Armatures;
import yesman.epicfight.world.damagesource.StunType;

/** Timings (seconds) must match the key poses in tools/make_anims.py. */
public final class GuardAnimations {
    public static AnimationAccessor<StaticAnimation> HOLD;
    public static AnimationAccessor<BasicAttackAnimation> AUTO1, AUTO2, AUTO3, AUTO4, AUTO5;
    public static AnimationAccessor<DashAttackAnimation> DASH;
    public static AnimationAccessor<AirSlashAnimation> AIR;

    public static void register(AnimationRegistryEvent event) {
        event.newBuilder(StoneGuard.MODID, GuardAnimations::build);
    }

    private static void build(AnimationBuilder builder) {
        HOLD = builder.nextAccessor("biped/living/hold_guard_spear",
                a -> new StaticAnimation(true, a, Armatures.BIPED));

        AUTO1 = builder.nextAccessor("biped/combat/guard_auto1",
                a -> new BasicAttackAnimation(0.12F, 0.22F, 0.36F, 0.55F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED));

        AUTO2 = builder.nextAccessor("biped/combat/guard_auto2",
                a -> new BasicAttackAnimation(0.12F, 0.22F, 0.44F, 0.62F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED));

        // two separate hits
        AUTO3 = builder.nextAccessor("biped/combat/guard_auto3",
                a -> new BasicAttackAnimation(0.10F, a, Armatures.BIPED,
                        new Phase(0.0F, 0.18F, 0.18F, 0.30F, 0.36F, 0.36F, Armatures.BIPED.get().toolR, null),
                        new Phase(0.36F, 0.42F, 0.42F, 0.56F, 0.72F, Float.MAX_VALUE, Armatures.BIPED.get().toolR, null)));

        AUTO4 = builder.nextAccessor("biped/combat/guard_auto4",
                a -> new BasicAttackAnimation(0.14F, 0.28F, 0.55F, 0.72F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED)
                        .addProperty(AttackPhaseProperty.MAX_STRIKES_MODIFIER, ValueModifier.adder(3)));

        AUTO5 = builder.nextAccessor("biped/combat/guard_auto5",
                a -> new BasicAttackAnimation(0.14F, 0.46F, 0.64F, 0.98F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED)
                        .addProperty(AttackPhaseProperty.DAMAGE_MODIFIER, ValueModifier.multiplier(1.7F))
                        .addProperty(AttackPhaseProperty.IMPACT_MODIFIER, ValueModifier.multiplier(2.0F))
                        .addProperty(AttackPhaseProperty.STUN_TYPE, StunType.KNOCKDOWN));

        DASH = builder.nextAccessor("biped/combat/guard_dash",
                a -> new DashAttackAnimation(0.12F, 0.24F, 0.26F, 0.50F, 0.75F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED, true));

        AIR = builder.nextAccessor("biped/combat/guard_airslash",
                a -> new AirSlashAnimation(0.10F, 0.22F, 0.42F, 0.55F, null, Armatures.BIPED.get().toolR, a, Armatures.BIPED));
    }

    private GuardAnimations() {}
}
