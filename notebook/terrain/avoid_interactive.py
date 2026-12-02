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


class FltaDemo:
	def __init__(self, aircraft: FltaAircraft, escape: FltaEscape):
		self.aircraft = aircraft
		self.escape = escape

		self.setup_plot()
		self.setup_slider()

		self.update_plot()

	def setup_slider(self):
		self.slider = {}

		self.add_slider(
			self.fig.add_axes([0.95, 0.10, 0.03, 0.4]),
			"H",
			1000.0,
			0.0,
			2000.0,
			5,
			orientation="vertical",
			callback=self.test,
		)
		self.add_rangeslider(
			self.fig.add_axes([0.10, 0.03, 0.7, 0.025]),
			"A",
			400.0,
			450.0,
			-100.0,
			2000.0,
			5,
			callback=self.test,
		)

	def add_rangeslider(
		self,
		axe,
		name,
		va,
		vb,
		vmin,
		vmax,
		step,
		orientation="horizontal",
		callback=None,
	):
		from matplotlib.widgets import RangeSlider

		slider = RangeSlider(
			axe,
			name,
			vmin,
			vmax,
			valinit=(va, vb),
			valstep=step,
			orientation=orientation,
		)
		slider.on_changed(callback if callback is not None else self.update_plot)
		self.slider[name] = slider

	def add_slider(
		self, axe, name, vini, vmin, vmax, step, orientation="horizontal", callback=None
	):
		from matplotlib.widgets import Slider

		slider = Slider(
			axe, name, vmin, vmax, valinit=vini, valstep=step, orientation=orientation
		)
		slider.on_changed(callback if callback is not None else self.update_plot)
		self.slider[name] = slider

	@property
	def Tx(self):
		# time required to reach the escape horizontal speed, if lower than the current speed
		dx = max(self.aircraft.vh - self.escape.vy, 0.0)
		return dx / self.escape.ax

	@property
	def Tz(self):
		# time required to reach the escape vertical speed, if lower than the current speed
		dz = self.aircraft.vz - self.escape.vz
		return abs(dz) / self.escape.az

	def x1_of_t(self, t):
		return self.aircraft.vh * t - self.escape.ax * t**2 / 2.0

	def x2_of_t(self, t):
		return self.escape.vy * (t - self.Tx) + self.Xt

	def t_of_x1(self, x):
		u = math.sqrt(max(0.0, self.aircraft.vh**2 - 2.0 * self.escape.ax * x))
		return (self.aircraft.vh - u) / self.escape.ax

	def t_of_x2(self, x):
		return ((x - self.Xt) / self.escape.vy) + self.Tx

	def z1_of_t(self, t):
		return (
			((self.escape.az * t**2) / 2.0) + self.aircraft.vz * t + self.aircraft.alt
		)

	def z2_of_t(self, t):
		return self.escape.vz * (t - self.Tz) + self.Zt

	def z1_of_x(self, x):
		xp = self.t_of_x1(x)
		return (
			(self.aircraft.vz * xp) + xp**2 * (self.escape.az / 2.0) + self.aircraft.alt
		)

	def z2_of_x(self, x):
		return (
			self.z1_of_t(self.t_of_x2(x))
			if self.Tx <= self.Tz
			else self.z2_of_t(self.t_of_x1(x))
		)

	def z3_of_x(self, x):
		return self.z2_of_t(self.t_of_x2(x))

	@property
	def Xt(self):
		return self.x1_of_t(self.Tx)

	@property
	def Zt(self):
		return self.z1_of_t(self.Tz)

	@property
	def Tw(self):
		return 0.0 if 0.0 <= self.aircraft.vz else (-self.aircraft.vz / self.escape.az)

	@property
	def Zw(self):
		# depends on z1_of_t, z2_of_t, Tw and Tz
		return self.z1_of_t(self.Tw) if self.Tw <= self.Tz else self.z2_of_t(self.Tw)

	@property
	def Xw(self):
		return self.x1_of_t(self.Tw) if self.Tw <= self.Tx else self.x2_of_t(self.Tw)

	@property
	def X1(self):
		return self.x1_of_t(self.Tx) if self.Tx <= self.Tz else self.x1_of_t(self.Tz)

	@property
	def X2(self):
		return self.x2_of_t(self.Tz) if self.Tx <= self.Tz else self.x1_of_t(self.Tx)

	def test(self, obstacle: FltaObstacle):

		self.update_obstacle(obstacle)

	def update_obstacle(self, obstacle: FltaObstacle):
		axe = self.axe

		for line in self.obs_lst:
			line.remove()
		self.obs_lst = []

		r = math.hypot(obstacle.a, obstacle.h - self.aircraft.alt)
		a = math.atan2(self.aircraft.vz, self.aircraft.vh)
		self.obs_lst.append(
			axe["C"].plot(
				[0, r * math.cos(a)],
				[self.aircraft.alt, self.aircraft.alt + r * math.sin(a)],
				"k--",
				alpha=0.5,
			)
		)

		self.obs_lst.append(
			axe["C"].plot(
				[obstacle.a, obstacle.a, obstacle.b, obstacle.b],
				[self.Zw - 50, obstacle.h, obstacle.h, self.Zw - 50],
				color="tab:red",
			)
		)

	def setup_plot(self):

		self.obs_lst = []

		fig, axe = plt.subplot_mosaic(
			[["A", "B"], ["C", "C"]],
			gridspec_kw={"bottom": 0.15},
		)

		axe["A"].set_title("X(t)")
		axe["A"].set_xlabel("t")
		axe["A"].set_ylabel("X")
		axe["A"].grid(True)

		axe["B"].set_title("Z(t)")
		axe["B"].set_xlabel("t")
		axe["B"].set_ylabel("Z")
		axe["B"].grid(True)

		axe["C"].set_title("Z(X)")
		axe["C"].set_xlabel("X")
		axe["C"].set_ylabel("Z")
		axe["C"].grid(True)

		self.axe = axe
		self.fig = fig

	def update_plot(self):
		self.update_plot_A()
		self.update_plot_B()
		self.update_plot_C()

		self.fig.canvas.draw_idle()

	def update_plot_A(self):
		axe = self.axe
		aircraft = self.aircraft

		for line in axe["A"].lines:
			line.remove()

		axe["A"].plot(
			[0, 2.0 * self.Tx], [0, 2.0 * aircraft.vh * self.Tx], "k--", alpha=0.5
		)

		xa_arr = np.linspace(0, self.Tx, 32)
		axe["A"].plot(xa_arr, [self.x1_of_t(i) for i in xa_arr])

		xb_arr = np.linspace(self.Tx, 2.0 * self.Tx, 32)
		axe["A"].plot(xb_arr, [self.x2_of_t(i) for i in xb_arr])

		axe["A"].plot([self.Tw], [self.Xw], "ro")
		axe["A"].axvline(self.Tx, color="tab:purple")

		self.fig.canvas.draw_idle()

	def update_plot_B(self):
		axe = self.axe
		aircraft = self.aircraft

		for line in axe["B"].lines:
			line.remove()

		axe["B"].plot(
			[0, 2.0 * self.Tz],
			[aircraft.alt, aircraft.alt + (2.0 * aircraft.vz * self.Tz)],
			"k--",
			alpha=0.5,
		)

		xa_arr = np.linspace(0, self.Tz, 32)
		axe["B"].plot(xa_arr, [self.z1_of_t(i) for i in xa_arr])

		xb_arr = np.linspace(self.Tz, 2.0 * self.Tz, 32)
		axe["B"].plot(xb_arr, [self.z2_of_t(i) for i in xb_arr])

		axe["B"].plot([self.Tw], [self.Zw], "ro")
		axe["B"].axvline(self.Tz, color="tab:olive")

		self.fig.canvas.draw_idle()

	def update_plot_C(self):
		axe = self.axe
		aircraft = self.aircraft

		for line in axe["C"].lines:
			line.remove()

		axe["C"].set_xlabel("X")
		axe["C"].set_ylabel("Z")

		x0_arr = np.linspace(0, self.X1, 32)
		axe["C"].plot(x0_arr, [self.z1_of_x(i) for i in x0_arr])
		axe["C"].grid(True)

		x1_arr = np.linspace(self.X1, self.X2, 32)
		axe["C"].plot(x1_arr, [self.z2_of_x(i) for i in x1_arr])
		axe["C"].grid(True)

		x2_arr = np.linspace(self.X2, self.X2 * 2, 32)
		axe["C"].plot(x2_arr, [self.z3_of_x(i) for i in x2_arr])
		axe["C"].grid(True)

		if self.Tx <= self.Tz:
			axe["C"].axvline(self.X1, color="tab:purple")
			axe["C"].axvline(self.X2, color="tab:olive")
		else:
			axe["C"].axvline(self.X1, color="tab:olive")
			axe["C"].axvline(self.X2, color="tab:purple")

		self.fig.canvas.draw_idle()


FltaDemo(
	FltaAircraft(1000.0, -3.0, 48.0),
	FltaEscape(),
).test(FltaObstacle(400.0, 450.0, 1030.0))

plt.show()
