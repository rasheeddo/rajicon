#!/bin/bash

sleep 5 

project=dev_ws/src/rajicon

export DISPLAY=:0.0
export LOGFILE=/home/$USER/$project/autostart_scripts/sbus_handler.log
source /home/$USER/$project/autostart_scripts/ROS_CONFIG.txt

FILESIZE=$(stat -c%s "$LOGFILE")
FILESIZE_LIMIT=200000000
if [ "$FILESIZE" -gt "$FILESIZE_LIMIT" ];
then
    echo "LOGFILE is $FILESIZE, remove the file"
	rm $LOGFILE
else
    echo "LOGFILE is $FILESIZE" >> $LOGFILE
fi


while true
do
		echo >>$LOGFILE
		echo "----------------------------------------------" >> $LOGFILE
		date >> $LOGFILE

		echo "Starting ros2 run rajicon sbus_to_uart --ros-args -p cmd_vel_out:=True" >> $LOGFILE
		
		ros2 run rajicon sbus_to_uart --ros-args -p cmd_vel_out:=True >> $LOGFILE

		echo "program seems to have stopped" >> $LOGFILE

		date >> $LOGFILE
		sleep 1

done
