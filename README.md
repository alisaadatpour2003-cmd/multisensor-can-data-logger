# Multisensor CAN Data Logger

A Linux SocketCAN recorder developed in the ROS 1 Hexa workspace. The recovered source captures IMU, EMG, plantar-pressure insole and load-cell frames, timestamping data for per-sensor CSV, a merged time series and Excel export. The recorder tracks frame rate and sensor disconnects. A WebSocket front end receives sensor selections, recording commands and notes.

## Data formats and offline replay

```sh
python examples/check_synthetic_frames.py
```

The example runs six of the original decoder functions against deterministic byte sequences without importing the live recorder, opening CAN or creating a recording.

| Sensor | Sample format |
| --- | --- |
| IMU | Three CAN frame lengths. The 8-byte frame contains three scaled signed angles and a gyro axis. The other lengths carry the remaining gyro and accelerometer axes. |
| EMG | Four big-endian unsigned words per 8-byte frame. |
| Insole | Four little-endian unsigned pressure values per 8-byte frame. |
| Load cell | Two little-endian unsigned words. |

## EMG acquisition and session logging

The EMG branch selects frames by CAN identifier, decodes each eight-byte payload as four unsigned 16-bit big-endian channel values and writes them with the CAN receive timestamp. The session recorder combines these streams with IMU, insole-pressure and load-cell recordings for downstream review.

The [standalone EMG prototype](examples/historical/EMG6.py) maps three CAN identifiers to four channels each. It captures the earlier CAN-to-CSV workflow. The synthetic decoder check above is the hardware-independent way to review the payload format.

## Source and hardware scope

- [Logger](scripts/logger.py) and [class-based recorder](scripts/logger_class.py) implement parallel versions of the recording pipeline.
- [Monitor](scripts/websocket.py) preserves the browser control and status bridge. This export binds the service to localhost and disables host time changes. Database and recording outputs use relative paths.
- [Example manifest](config/sensor_manifest.example.csv) contains invented sensor labels and CAN IDs. Set `HEXA_SENSOR_MANIFEST` to configure the actual connected sensors and related frame IDs.
- The [catkin package](package.xml) retains the ROS messages and older KaCANOpen motor experiments for context. Reproducing those targets requires ROS 1, the compatible KaCANOpen workspace, SocketCAN and a locally supplied device dictionary. The historical launch helpers have deployment-specific dependencies.
- The [CAN/EMG experiments](examples/historical) show the standalone acquisition path from the same backup. Their original defaults can open a physical CAN interface.

The decoder example and Python/package syntax were checked locally. Device timing, the full ROS 1 build, historical launch behavior and motor operation require their original hardware and runtime. The image contents were selected by source path. The Git history reflects this import and carries no recorded patient rows, local database, or file-system image.
