#ifndef FLTA_OBSTACLE_H
#define FLTA_OBSTACLE_H

typedef struct { // all parameters here MUST be strictly positive
    float vz; // highest vertical speed used to escape
    float az; // allowed vertical acceleration to reach the highest vz
    float vy; // speed at which we shall decelerate to escape (put a very high value to disable the slowdown)
    float ax; // allowed deceleration to reach vy
} S_flta_escape_param_T;

typedef struct {
    float alt; // current altitude, in MSL, the frame of reference of the terrain
    float vz;  // current vertical speed
    float vh;  // current horizontal speed
} S_flta_current_aircraft_T;

typedef struct {
    float a; // distance to the start of this obstacle
    float b; // distance to the end of this obstacle
    float h; // height of this obstacle, in MSL
} S_flta_test_obstacle_T;

/* Returns 1 (true) if the obstacle does NOT intersect the escape trajectory,
 * 0 (false) otherwise. */
int flta_test_obstacle(const S_flta_current_aircraft_T *aircraft,
                       const S_flta_escape_param_T *escape,
                       const S_flta_test_obstacle_T *obstacle);

#endif /* FLTA_OBSTACLE_H */

#include "flta_obstacle.h"

#include <assert.h>
#include <math.h>

typedef struct {
    float vh0;
    float vz0;
    float alt0;
    float vy;
    float ax;
    float vz_esc;
    float az;
    float tx;
    float xt;
    float tz;
    float zt;
} S_traj_ctx_T;

static inline float x1_of_t(const S_traj_ctx_T *c, float t) {
    return c->vh0 * t - 0.5f * c->ax * t * t;
}

static inline float x2_of_t(const S_traj_ctx_T *c, float t) {
    return c->vy * (t - c->tx) + c->xt;
}

static inline float z1_of_t(const S_traj_ctx_T *c, float t) {
    return 0.5f * c->az * t * t + c->vz0 * t + c->alt0;
}

static inline float z2_of_t(const S_traj_ctx_T *c, float t) {
    return c->vz_esc * (t - c->tz) + c->zt;
}

/* Inverse de x1_of_t sur [0, tx] */
static inline float t_of_x1(const S_traj_ctx_T *c, float x) {
    float disc = fmaxf(0.0f, c->vh0 * c->vh0 - 2.0f * c->ax * x);
    float u = sqrtf(disc);
    return (c->vh0 - u) / c->ax;
}

/* Inverse de x2_of_t pour x >= xt */
static inline float t_of_x2(const S_traj_ctx_T *c, float x) {
    return ((x - c->xt) / c->vy) + c->tx;
}

static inline float z1_of_x(const S_traj_ctx_T *c, float x) {
    float t1 = t_of_x1(c, x);
    return z1_of_t(c, t1);
}

static inline float z_of_x(const S_traj_ctx_T *c, float x) {
    if (c->tx <= c->tz) {
        float x1_lim = x1_of_t(c, c->tx); /* == c->xt */
        float x2_lim = x2_of_t(c, c->tz);
        if (x <= x1_lim) {
            return z1_of_x(c, x);
        }
        if (x <= x2_lim) {
            return z1_of_t(c, t_of_x2(c, x));
        }
        return z2_of_t(c, t_of_x2(c, x));
    } else {
        float x1_lim = x1_of_t(c, c->tz);
        float x2_lim = x1_of_t(c, c->tx); /* == c->xt */
        if (x <= x1_lim) {
            return z1_of_x(c, x);
        }
        if (x <= x2_lim) {
            return z2_of_t(c, t_of_x1(c, x));
        }
        return z2_of_t(c, t_of_x2(c, x));
    }
}

int flta_test_obstacle(const S_flta_current_aircraft_T *aircraft,
                       const S_flta_escape_param_T *escape,
                       const S_flta_test_obstacle_T *obstacle) {
    assert(aircraft != NULL && escape != NULL && obstacle != NULL);
    assert(0.0f < escape->vz);
    assert(0.0f < escape->az);
    assert(0.0f < escape->vy);
    assert(0.0f < escape->ax);

    float dx = fmaxf(aircraft->vh - escape->vy, 0.0f);
    float tx = dx / escape->ax;
    float xt = aircraft->vh * tx - 0.5f * escape->ax * tx * tx;

    float dz = aircraft->vz - escape->vz;
    float tz = fabsf(dz) / escape->az;
    float zt = 0.5f * escape->az * tz * tz + aircraft->vz * tz + aircraft->alt;

    S_traj_ctx_T ctx = {
        .vh0 = aircraft->vh,
        .vz0 = aircraft->vz,
        .alt0 = aircraft->alt,
        .vy = escape->vy,
        .ax = escape->ax,
        .vz_esc = escape->vz,
        .az = escape->az,
        .tx = tx,
        .xt = xt,
        .tz = tz,
        .zt = zt,
    };

    float tl = (0.0f <= aircraft->vz) ? 0.0f : (-aircraft->vz / escape->az);
    float zl = (tl <= tz) ? z1_of_t(&ctx, tl) : z2_of_t(&ctx, tl);

    if (obstacle->h <= zl) {
        return 1; /* L'obstacle est sous le point le plus bas de la trajectoire */
    }

    /* Si l'obstacle est déjà passé (b <= 0), pas d'intersection */
    if (obstacle->b <= 0.0f) {
        return 1;
    }

    /* Pour une trajectoire croissante en z(x), tester l'entrée de l'obstacle
     * (ou x = 0 si l'obstacle commence derrière l'avion, a < 0) suffit */
    float x_check = fmaxf(obstacle->a, 0.0f);
    float z_traj = z_of_x(&ctx, x_check);

    return (z_traj > obstacle->h) ? 1 : 0;
}