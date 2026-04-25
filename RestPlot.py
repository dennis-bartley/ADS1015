
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = [7.50, 3.50]
plt.rcParams["figure.autolayout"] = True

speed = [5.0, 5.1, 5.1, 5.2, 5.1, 5.0]
direction = [90, 85, 87, 90, 91, 95)
time = [0, 1, 2, 3, 4, 5)

ax1 = plt.subplot()
l1, = ax1.plot(speed, time, color='red')
ax2 = ax1.twinx()
l2, = ax2.plot(direction, time,  color='orange')

plt.legend([l1, l2], ["speed", "direction"])

plt.show()