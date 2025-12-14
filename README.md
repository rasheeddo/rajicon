# RAJICON

RAJICON is world in Japanese from full term as "Rajio Kontororu" or from English "Radio Controller". The term is widely for Radio-Controlled Car group.

This project is to use radio controller advantage for a robot application.

## Deps

`sudo pip3 install -r requirements.txt`

## Raspberry Pi setup

Make sure to enable UART on config.txt file,

```sh
## Open config.txt with vim editor
sudo vim /boot/firmware/config.txt

## add following to the config.txt file.
## then save and exit.
dtparam=uart0=on

```

## SBUS-UART Converter

`ros2 run rajicon sbus_to_uart`

### Parameters 

- `uart` : The /dev/tty*** device where the SBUS-UART converter is connected to.

- `cmd_vel_out` : To output `/cmd_vel` topic or not, this will use CH2 of SBUS as linear velocity X, and CH1 as angular velocity Z.

- `vx_max` : a maximum linear velocity X to map with CH2 max

- `wz_max` : a maximum angular velocity Z to map with CH1 max

### Topics

- `/sbus/ch` : a 16 channels of SBUS value in std_msgs/msg/Int16MultiArray

- `/sbus/fs` : a failsafe flag to inform that receiver and transmitter is cut-off