#!/usr/bin/env python3


import math
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np


@dataclass(slots=True)
class FltaAircraft:
	alt: float = 1000.0
	vz: float = 0.0
	vh: float = 48.0


@dataclass(slots=True)
class FltaEscape:
	vz: float = 5.0
	az: float = 1.0
	vy: float = 36.0
	ax: float = 2.5


@dataclass(slots=True)
class FltaObstacle:
	a: float = 1000.0
	b: float = 1200.0
	h: float = 1100.0


def test_single_obstacle(aircraft, escape, obstacle):
	# return True if the obstacle does NOT intersect the escape trajectory, False otherwise

	assert 0 < escape.vz
	assert 0 < escape.az
	assert 0 < escape.vy
	assert 0 < escape.ax

	assert obstacle.a < obstacle.b

	if obstacle.b <= 0.0:
		print("Obstacle is behind the aircraft")
		return True

	##====  x(t)  ============
	dx = max(aircraft.vh - escape.vy, 0.0)

	# time required to reach the escape horizontal speed, if lower than the current speed
	Tx = dx / escape.ax

	def x1_of_t(t):
		return aircraft.vh * t - escape.ax * t**2 / 2.0

	Xt = x1_of_t(Tx)

	def x2_of_t(t):
		return escape.vy * (t - Tx) + Xt

	##====  z(t)  ============
	dz = aircraft.vz - escape.vz

	# time required to reach the the escape vertical velocity
	Tz = abs(dz) / escape.az

	def z1_of_t(t):
		return ((escape.az * t**2) / 2.0) + aircraft.vz * t + aircraft.alt

	Zt = z1_of_t(Tz)

	def z2_of_t(t):
		return escape.vz * (t - Tz) + Zt

	Tw = 0.0 if 0.0 <= aircraft.vz else (-aircraft.vz / escape.az)
	Zw = z1_of_t(Tw) if Tw <= Tz else z2_of_t(Tw)

	if obstacle.h <= Zw:
		print("Obstacle is below the lowest position of the aircraft")
		return True

	Xw = x1_of_t(Tw) if Tw <= Tx else x2_of_t(Tw)

	def t_of_x1(x):
		u = math.sqrt(max(0.0, aircraft.vh**2 - 2.0 * escape.ax * x))
		return (aircraft.vh - u) / escape.ax

	def z1_of_x(x):
		x1 = t_of_x1(x)
		return (aircraft.vz * x1) + x1**2 * (escape.az / 2.0) + aircraft.alt

	def t_of_x2(x):
		return ((x - Xt) / escape.vy) + Tx

	if Tx <= Tz:  # it is faster to reach the horizontal speed than the vertical speed
		print("Tx <= Tz")

		# distance à laquelle on atteind escape.vy
		X1 = x1_of_t(Tx)
		# distance à laquelle on atteind escape.vz
		X2 = x2_of_t(Tz)

		def z2_of_x(x):
			return z1_of_t(t_of_x2(x))

	else:  # it is faster to reach the vertical speed
		print("Tz < Tx")

		# distance à laquelle on atteind escape.vz
		X1 = x1_of_t(Tz)
		# distance à laquelle on atteind escape.vy
		X2 = x1_of_t(Tx)

		def z2_of_x(x):
			return z2_of_t(t_of_x1(x))

	if obstacle.b <= X1 and obstacle.h <= z1_of_x(obstacle.b):
		print("Obstacle is below the first part of the trajectory")
		return True

	def z3_of_x(x):
		return z2_of_t(t_of_x2(x))

	fig, axe = plt.subplot_mosaic([["A", "B"], ["C", "C"]])

	xa_arr = np.linspace(0, Tx, 32)
	axe["A"].plot([0, 2.0 * Tx], [0, 2.0 * aircraft.vh * Tx], "k--", alpha=0.5)
	axe["A"].plot(xa_arr, [x1_of_t(i) for i in xa_arr])
	axe["A"].set_xlabel("t")
	axe["A"].set_ylabel("X")

	xb_arr = np.linspace(Tx, 2.0 * Tx, 32)
	axe["A"].plot(xb_arr, [x2_of_t(i) for i in xb_arr])
	axe["A"].plot([Tw], [Xw], "ro")
	axe["A"].axvline(Tx, color="tab:purple")
	axe["A"].grid(True)

	xa_arr = np.linspace(0, Tz, 32)
	axe["B"].plot(
		[0, 2.0 * Tz],
		[aircraft.alt, aircraft.alt + (2.0 * aircraft.vz * Tz)],
		"k--",
		alpha=0.5,
	)
	axe["B"].plot(xa_arr, [z1_of_t(i) for i in xa_arr])
	axe["B"].set_xlabel("t")
	axe["B"].set_ylabel("Z")

	xb_arr = np.linspace(Tz, 2.0 * Tz, 32)
	axe["B"].plot(xb_arr, [z2_of_t(i) for i in xb_arr])
	axe["B"].plot([Tw], [Zw], "ro")
	axe["B"].axvline(Tz, color="tab:olive")
	axe["B"].grid(True)

	axe["C"].set_xlabel("X")
	axe["C"].set_ylabel("Z")

	x0_arr = np.linspace(0, X1, 32)
	axe["C"].plot(x0_arr, [z1_of_x(i) for i in x0_arr])
	axe["C"].grid(True)

	r = math.hypot(obstacle.a, obstacle.h - aircraft.alt)
	a = math.atan2(aircraft.vz, aircraft.vh)
	axe["C"].plot(
		[0, r * math.cos(a)],
		[aircraft.alt, aircraft.alt + r * math.sin(a)],
		"k--",
		alpha=0.5,
	)

	x1_arr = np.linspace(X1, X2, 32)
	axe["C"].plot(x1_arr, [z2_of_x(i) for i in x1_arr])
	axe["C"].grid(True)

	x2_arr = np.linspace(X2, obstacle.b * 1.01, 32)
	axe["C"].plot(x2_arr, [z3_of_x(i) for i in x2_arr])
	axe["C"].grid(True)

	if Tx <= Tz:
		axe["C"].axvline(X1, color="tab:purple")
		axe["C"].axvline(X2, color="tab:olive")
	else:
		axe["C"].axvline(X1, color="tab:olive")
		axe["C"].axvline(X2, color="tab:purple")

	axe["C"].plot([Xw], [Zw], "ro")
	axe["C"].plot(
		[obstacle.a, obstacle.a, obstacle.b, obstacle.b],
		[Zw - 50, obstacle.h, obstacle.h, Zw - 50],
	)

	plt.show()


test_single_obstacle(
	FltaAircraft(1000.0, -3.0, 48.0),
	FltaEscape(),
	FltaObstacle(400.0, 450.0, 1030.0),
)
