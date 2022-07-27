#  This file is part of Baritone.
#
#  Baritone is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Lesser General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  Baritone is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Lesser General Public License for more details.
#
#  You should have received a copy of the GNU Lesser General Public License
#  along with Baritone.  If not, see <https://www.gnu.org/licenses/>.

import subprocess as sp
import time
import urllib.request
import os
from pathlib import Path
import sys


if 'win' in sys.platform:
    proc = sp.run(["build"], shell=True)

    javaLocationProcess = sp.run(['where', 'java'], stdout=sp.PIPE)
elif 'linux' in sys.platform:
    sp.run(["chmod", "+x", "build"])
    proc = sp.run(["./build"], shell=True)

    javaLocationProcess = sp.run(['which', 'java'], stdout=sp.PIPE)
else:
    print("Unsupported OS")
    exit(-1)

javaLocation = javaLocationProcess.stdout.decode("utf-8").split("\n")[0].strip().replace("\\", "/")
currentPath = os.getcwd().replace('\\', '/')
with open("HeadlessMC/config.properties", "w") as f:
    f.write(f"hmc.java.versions={javaLocation}\n")
    f.write(f"hmc.mcdir={currentPath}/mc")

if os.path.exists("mc/libraries/com/baritone/1.12/standalone.jar"):
    os.remove("mc/libraries/com/baritone/1.12/standalone.jar")

f = open(r'mc/versions/baritone/baritone.json', 'r')    # pass an appropriate path of the required file
lines = f.readlines()
lines[27] = f'"url": "file://{currentPath}/../dist/baritone-unoptimised-1.2.15.jar" \n'    # n is the line number you want to edit; subtract 1 as indexing of list starts from 0
f.close()   # close the file and reopen in write mode to enable writing to file; you can also open in append mode and use "seek", but you will have some unwanted old data if the new data is shorter in length.

f = open(r'mc/versions/baritone/baritone.json', 'w')
f.writelines(lines)
# do the remaining operations on the file
f.close()

times = []
movesList = []

for i in range(5):
    proc = sp.Popen(["java", "-jar", "hmc.jar"], stdout=sp.PIPE, stdin=sp.PIPE)  # hmc.jar is a custom version which can be found on my github as the usual version of HeadlessMc requires an MC account
    time.sleep(1)

    proc.stdin.write("launch baritone -lwjgl -paulscode \n".encode("utf-8"))
    proc.stdin.flush()

    lastLine = proc.stdout.readline().decode("utf-8")
    while "Could not authorize you against Realms server: Invalid session id" not in lastLine:
        lastLine = proc.stdout.readline().decode("utf-8")

    print("Joining world")
    proc.stdin.write("click 1 \n".encode("utf-8"))  # single player
    proc.stdin.flush()
    time.sleep(0.1)

    proc.stdin.write("click 3 \n".encode("utf-8"))  # create new world
    proc.stdin.flush()
    time.sleep(0.1)

    proc.stdin.write("text 10 baritone \n".encode("utf-8"))  # set the seed to baritone
    proc.stdin.flush()
    time.sleep(0.1)

    proc.stdin.write("click 0 \n".encode("utf-8"))  # create the world
    proc.stdin.flush()
    time.sleep(0.1)

    lastLine = proc.stdout.readline().decode("utf-8")
    while "joined the game" not in lastLine:
        lastLine = proc.stdout.readline().decode("utf-8")

    proc.stdin.write("click 3 \n".encode("utf-8"))  # create new world
    proc.stdin.flush()
    time.sleep(0.1)

    proc.stdin.write("msg \"#set chatDebug true\" \n".encode("utf-8"))  # we want chat debug to be enabled
    proc.stdin.flush()
    time.sleep(10)

    proc.stdin.write("msg \"#goto -72 251\" \n".encode("utf-8"))  # spawn point can change within 21 blocks, just head to one point without benchmarking
    proc.stdin.flush()

    lastLine = proc.stdout.readline().decode("utf-8")
    totalMillis = 0
    totalMoves = 0
    while "All done." not in lastLine:
        lastLine = proc.stdout.readline().decode("utf-8").strip()
        if lastLine:
            print(lastLine)


    proc.stdin.write("msg \"#goto -63 2000\" \n".encode("utf-8"))  # path
    proc.stdin.flush()

    lastLine = proc.stdout.readline().decode("utf-8")
    totalMillis = 0
    totalMoves = 0
    while "All done." not in lastLine:
        lastLine = proc.stdout.readline().decode("utf-8").strip()
        if lastLine:
            print(lastLine)
            if "Took" in lastLine and "movements considered" in lastLine:
                bitOfLineWeCareAbout = lastLine.split("Took")[1].replace("ms,", "")
                millis, movements = bitOfLineWeCareAbout.split(" ")[1:3]
                totalMillis += int(millis)
                totalMoves += int(movements)

    proc.stdin.write("quit".encode("utf-8"))  # we need to quit mc first, just to make sure things happen cleanly
    proc.stdin.flush()
    time.sleep(5)

    proc.kill()  # we kill the process just incase it isn't closing quit enough

    times.append(totalMillis)
    movesList.append(totalMoves)
    print(f"Path took {totalMillis} ms to complete, in which {totalMoves} movements were considered")

averageMillis = sum(times) / len(times)
averageMoves = sum(movesList) / len(movesList)

print(f"The average is {averageMillis} to consider {averageMoves}")
