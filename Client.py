from json.decoder import JSONDecodeError
import socket # needed for using sockets for networking
import json # needed to convert dicts to json form
            # (this is useful since it can convert variables to their values in the json string)
import PySimpleGUI as sg # needed for the GUI; abbreviated for ease of use
import threading # for listening for server notifications
from PySimpleGUI.PySimpleGUI import pin
from file_read_backwards import FileReadBackwards # needed to read the file backwards
# from time import sleep
'ASCII comment titles generated with https://patorjk.com/software/taag/#p=display&f=Mono+9&t=Functions&x=none&v=4&h=4&w=80&we=false using font "Mono 9"'

# FOR WRITING TIMESTAMPS ONLY
import time

# IP of server and port for access
HOST = "127.0.0.1"
PORT = 65432
# id_token for this Client program
id_token = "Test_User_1"
run_listener = threading.Event()
# to stop the listener at the end and close the socket
stop_listener = threading.Event()
font_size = 12


# create/access the settings file in current directory
settings = sg.UserSettings(filename="settings.json", path=".")

# if the file + setting do not yet exist, create them with default
if settings["font_size"] == None:
    settings["font_size"] = 3
else:
    font_size = settings["font_size"]



# ▄▄▄▄▄▄                        ▄      ▀
# █      ▄   ▄  ▄ ▄▄    ▄▄▄   ▄▄█▄▄  ▄▄▄     ▄▄▄   ▄ ▄▄    ▄▄▄
# █▄▄▄▄▄ █   █  █▀  █  █▀  ▀    █      █    █▀ ▀█  █▀  █  █   ▀
# █      █   █  █   █  █        █      █    █   █  █   █   ▀▀▀▄
# █      ▀▄▄▀█  █   █  ▀█▄▄▀    ▀▄▄  ▄▄█▄▄  ▀█▄█▀  █   █  ▀▄▄▄▀



# function to re-pack the columns, taking a Tkinter widget and the options
def repack(widget, option):
    # set variable to packing info of the widget
    pack_info = widget.pack_info()
    # update the packing info
    pack_info.update(option)
    # re-pack the widget
    widget.pack(pack_info)


#function for sending requests to the server
def send_request(data):
    # stop the listener from running
    run_listener.clear()
    # wait so that the listener has stopped
    sleep(0.1)
    # set socket back to 10 seconds
    sock.settimeout(10)
    # send the specified data as UTF-8 binary to the server
    sock.sendall(data.encode())
    # bytearray that will contain cumulative packet data
    return_data = bytearray()
    # reading loop
    while True:
        sg.Print("Trying to recv data...", do_not_reroute_stdout=True)
        try:
            packet = sock.recv(1024)
        except TimeoutError:
            sg.Print("Attempting TimeoutError popup...", do_not_reroute_stdout=True)
            sg.popup("Error: Connection to the server timed out. Make sure your connection to the internet is stable and try again.",font=(None,font_size))
            sg.Print("TimeoutError popup created", do_not_reroute_stdout=True)
            break # skip this failed read and go back to normal function
        sg.Print("Data received", do_not_reroute_stdout=True)
        # add packet received to data
        return_data.extend(packet)
        sg.Print("Total data: " + return_data.decode(), do_not_reroute_stdout=True)
        try: # check if the data is complete by trying to convert json
            temp = return_data.decode()
            sg.Print("Packet decoded", do_not_reroute_stdout=True)
            temp = json.loads(temp)
            sg.Print("Json converted.", do_not_reroute_stdout=True)
            break
        except json.JSONDecodeError: # iterate and read again
            sg.Print("Packet unfinished.", do_not_reroute_stdout=True)

    # allow the listener to run
    run_listener.set()

    return return_data


# test function for carrying out 2+2
def test_function():
    # create a dictionary to hold the json request with test data and instructions
    request = {"header":{"id_token":id_token,"request_type":"Addition Test"},"data":{"num1":2, "num2":2}}
    # convert the dictionary to a json-form string
    request = json.dumps(request)
    # pass the json to the send_request function so that the request will be sent to the server
    response = send_request(request)
    # decode the response bytes
    response.decode()
    # convert the json into a dictionary so data can be accessed more easily
    response = json.loads(response)
    # return the data stored in the json response
    return response["data"]["total"]


def validate_input(input_text, input_type):
    match input_type: # check which type of input is given
        case "message": # case for message inputs
            if isinstance(input_text,str) == False: # check for wrong type
                sg.popup("Error: The input given to send as a message is invalid. Messages must be fewer than 1000 characters and greater than 1 character in length.",font=(None,font_size)) # create a error popup
                return False # return false to whatever called for validation
            if len(input_text) > 1000 or len(input_text) < 1: # len check
                sg.popup("Error: The input given to send as a message is invalid. Messages must be fewer than 1000 characters and greater than 1 character in length.",font=(None,font_size)) # create a error popup
                return False # return false to whatever called for validation
            else:
                return True # return true to whatever called for validation
        case "font_input": # case for font size inputs
            try: # try and convert to an int to see if it's possible
                size = int(input_text)
            except ValueError: # failure = not an int value
                sg.popup(
                    "Invalid Font Size Input - Font size must be an integer value",
                    title="Font Input Invalid",
                    font=(None,font_size)
                )
                return False
            if size > 100 or size < 1: # value limits
                sg.popup(
                    "Invalid Font Size Input - Font size must be a value between 1 and 100",
                    title="Font Input Invalid",
                    font=(None,font_size)
                )
                return False
            else:
                return True
        case _ : pass # if input_type is wrong, just give up


# function to send messages from input to the server
def send_message(message, current_chat): # message to send + chat to send to
    if validate_input(message,"message") == True:
        request = { # request JSON dict
            "header":{
                "id_token":id_token,
                "request_type":"MESSAGE", # appropriate type
                "chat_name":current_chat # destination must be included
            },
            "data":{
                "message":message # payload
            }
        }
        request = json.dumps(request)
        try:
            # send the given request
            response = send_request(request)
            # convert the json from binary to a dict
            response.decode()
            response = json.loads(response)
            # check that there is an error in the response
            if response["error"] != "None":
                # produce a popup if there is an error
                sg.popup(response["error"],font=(None,font_size))
        except:
            sg.Print("Except block triggered in send_message()", do_not_reroute_stdout=True)


# update a given chat (i.e receive a message)
def update_chat(chat_name):
    try:
        with FileReadBackwards(f"./Message_Histories/{chat_name}.jsonl", encoding="utf-8") as file_backwards:
            # read data from the file only once and assign to a variable for re-use
            file_data = file_backwards.readline()
            # check if the file is empty
            if file_data == "":
                latest_index = 0 # set latest index to zero (so next message will be 1)
            else:
                # read the last line, load it from a json to dict, get the key from the object
                # which will be the index
                latest_index = json.loads(file_data).keys()
                # convert the dict_key to an int
                latest_index = int(list(latest_index)[0])
    except:
        sg.popup("Error: Unable to access given chat. Either the chat does not exist or your account is not a member of this chat. Make sure you are logged into the correct account and you have not tampered with your app’s files.",font=(None,font_size))
        return None

    request = { # request JSON dict
        "header":{
            "id_token":id_token,
            "request_type":"UPDATEHISTORY", # appropriate type
            "chat_name":chat_name # destination must be included
        },
        "data":{
            "latest_index":str(latest_index)
        }
    }
    # send the request
    request = json.dumps(request)
    # receive and decode the response
    sg.Print("Attempting to send update request", do_not_reroute_stdout=True)
    response = send_request(request)
    sg.Print("Update response received: " + str(response), do_not_reroute_stdout=True)
    response.decode()
    sg.Print("Response decoded.", do_not_reroute_stdout=True)
    response = json.loads(response)
    sg.Print("Response converted from json.", do_not_reroute_stdout=True)
    # check that there is an error in the response
    if response["error"] != "None":
        sg.Print("Error found in update response, attempting popup...", do_not_reroute_stdout=True)
        # produce a popup if there is an error
        sg.popup(response["error"],font=(None,font_size))
    # proceed if there are no errors
    else:
        sg.Print("No error, continuing...", do_not_reroute_stdout=True)
        # get all the messages from the data object
        messages = response["data"]
        sg.Print("Messages extracted.", do_not_reroute_stdout=True)

        msg_stack = [] # stack for reversal
        # write to the chat history file
        with open(f"./Message_Histories/{chat_name}.jsonl", "a") as chat_file:
            sg.Print("History file opened.", do_not_reroute_stdout=True)
            # iterate over all the messages
            for index, payload in messages.items():
                sg.Print("Reading through messages...", do_not_reroute_stdout=True)
                # construct the json object to append
                message = json.dumps({index:payload})
                sg.Print("Message formatted.", do_not_reroute_stdout=True)
                msg_stack.append(message) # add messages to the stack
                sg.Print("Written " + message + " to stack.", do_not_reroute_stdout=True)
            # iterate through stack and write messages to file
            for i in range(len(msg_stack)):
                # get the message payload array from the stack
                stack_message = msg_stack.pop()
                chat_file.write("\n" + stack_message)

        with open("./TU1-TIME.txt", "a", encoding="utf-8") as timeFile:
            timeFile.write("RECV: "+str(time.time())+"\n")

        update_chat_gui(latest_index, chat_name)


# the function for the thread that will continuously listen for new notifications from the server
def notification_listener():
    print("Listener running...")
    while True:
        # end the listener when the program ends
        if stop_listener.is_set():
            print("Listener broken off.")
            break
        # wait until flag says that the listener can run
        run_listener.wait()
        # set a timeout to force polling of the flag
        sock.settimeout(0.1)
        try:
            # accept data
            data = sock.recv(2024)
            print(f"Received data:{json.loads(data.decode())}")
            # extract chat_name from json
            chat_name = json.loads(data.decode())["header"]["chat_name"]
            print("Chat name extracted: " + chat_name)
            print("Triggering update chat function")
            # use the notificaiton to update the chat
            update_chat(chat_name)
        except:
            pass
    sock.close()


def update_chat_gui(latest_index, chat_name):
    sg.Print("The gui update function has run...", do_not_reroute_stdout=True)
    msg_stack = [] # stack for reversal
    # read the correct chat history file backwards
    with FileReadBackwards(f"./Message_Histories/{chat_name}.jsonl", encoding="utf-8") as file_backwards:
        sg.Print("File opened...", do_not_reroute_stdout=True)
        # read data from the file only once and assign to a variable for re-use
        for line in file_backwards:
            sg.Print("Iterating through file...", do_not_reroute_stdout=True)
            # convert the dict key type to get an int
            try:
                index = int(list(json.loads(line).keys())[0])
            except:
                pass
            sg.Print("Set an index for a message.", do_not_reroute_stdout=True)
            if index > latest_index:
                try:
                    sg.Print("Attempting to get payload from the message...", do_not_reroute_stdout=True)
                    # extract the array from the message json & append
                    msg_stack.append(json.loads(line)[str(index)])
                    sg.Print("Successfully read the message.", do_not_reroute_stdout=True)
                except:
                    sg.Print("Failed to read the message.", do_not_reroute_stdout=True)
                    break # blank line read, so just ignore and stop reading
        for i in range(len(msg_stack)):
            sg.Print("Attempting to output the messages...", do_not_reroute_stdout=True)
            # get the message payload array from the stack
            text = msg_stack.pop()
            sg.Print("Message retrieved from stack.", do_not_reroute_stdout=True)
            text = text[0] + ">> " + text[1] # format the message
            sg.Print("Message text formatted", do_not_reroute_stdout=True)
            window[f"-OUT_{chat_name}-"].update(text + "\n", append=True)
            sg.Print("Message output!", do_not_reroute_stdout=True)

# Shift + Enter to add newline
def input_newline(event):
    event.widget.insert("insert", "\n") # insert the new line
    return "break"   # stop the <Return> handler so Shift+Enter doesn't submit



# ▄                                    ▄
# █       ▄▄▄   ▄   ▄   ▄▄▄   ▄   ▄  ▄▄█▄▄   ▄▄▄
# █      ▀   █  ▀▄ ▄▀  █▀ ▀█  █   █    █    █   ▀
# █      ▄▀▀▀█   █▄█   █   █  █   █    █     ▀▀▀▄
# █▄▄▄▄▄ ▀▄▄▀█   ▀█    ▀█▄█▀  ▀▄▄▀█    ▀▄▄  ▀▄▄▄▀
#                ▄▀
#               ▀▀



# direct chat left column, for selecting direct chats and also page switches
dc_column_left = [
    [sg.Button("Group Chats Page", font=(None,25))], # title text element
    [sg.Button("Test Chat",auto_size_button=False,font=(None,20),expand_x=True)] # button to represent chat selection
]


# direct chat right column, for reading and sending messages
dc_column_right = [
    [sg.Text("Test Username",expand_x=True,font=(None,40)),# title
        sg.Text("Font size:", font=(None,20)), # font size heading
        sg.Multiline(key="-FONT_INPUT_DC-", size=(10,1), no_scrollbar=True,default_text=str(font_size)), # font input box
        sg.Button("Submit", key="-SUBMIT_FONT_DC-")], # font submit button
    [sg.HorizontalSeparator()], # horizontal line
    [sg.Multiline(key="-OUT_Test_Direct-",wrap_lines=True,expand_x=True,expand_y=True, disabled=True, write_only=True,font=(None,font_size))], # chat output area - text wrapping enabled
    [
        sg.Column( # constraint for input
            [[sg.Multiline( # input box
                key="-DIRECT_CHAT_INPUT-",
                wrap_lines=True,
                expand_x=True,
                expand_y=True,
                # allow Enter key to trigger event
                enter_submits=True,
                font=(None, font_size),
            )]],
            key="-DC_INPUT_WRAP-",
            expand_x=True,
            expand_y=False,
            pad=(0, 0),
        ),
        sg.Button("Send",key="-SEND_MESSAGE2-",font=(None,20),bind_return_key=True)# input box
    ]
]


# this array will hold all of the elements for the direct chat window
dc_layout =[
    [
        sg.Column(
            dc_column_left, # use the left hand column layout
            key=("-DC_LEFT-"), # set the key for repacking
            expand_y=True, # expand to fill vertical space
            scrollable=True, # make the column scroallable
            vertical_scroll_only=True, # leave only the vertical scroll bar
            expand_x=True), # expand to fill horizontal space
        sg.VerticalSeparator(), # separator between left and right
        sg.Column(
            dc_column_right, # use the right hand column layout
            key=("-DC_RIGHT-"), # set the key for repacking
            expand_y=True, # expand to fill vertical space
            expand_x=True), # expand to fill horizontal space
    ],
]

# group chat left column, for selecting group chats and also page switches
gc_column_left = [
    [sg.Button("Direct Chats Page", font=(None,25))], # title text element
    [sg.Button("Test Group",auto_size_button=False,font=(None,20),expand_x=True)] # button to represent chat selection
]


# group chat right column, for reading and sending messages
gc_column_right = [
    [sg.Text("Test Group Chat Name",expand_x=True,font=(None,40)), #title
        sg.Text("Font size:", font=(None,20)), # font size heading
        sg.Multiline(key="-FONT_INPUT_GC-", size=(10,1), no_scrollbar=True,default_text=str(font_size)), # font input box
        sg.Button("Submit", key="-SUBMIT_FONT_GC-")], # font submit button
    [sg.HorizontalSeparator()], # horizontal line
    [
        sg.Multiline( # chat output area - text wrapping enabled
            key="-OUT_Test_Group-",
            wrap_lines=True,
            expand_x=True,
            expand_y=True,
            disabled=True,
            write_only=True,
            font=(None,font_size)
        ),
    ],
    [
        sg.Column( # constraint for input
                [[sg.Multiline( # input box
                    key="-TEST_GROUP_INPUT-",
                    wrap_lines=True,
                    expand_x=True,
                    expand_y=True,
                    # allow Enter key to trigger event
                    enter_submits=True,
                    font=(None, font_size),
                )]],
                key="-GC_INPUT_WRAP-",
                expand_x=True,
                expand_y=False,
                pad=(0, 0),
            ),
        sg.Button( # send button
            "Send",
            key="-SEND_MESSAGE1-",
            font=(None,20),
            bind_return_key=True
        )
    ]
]


gc_layout = [
    [
        sg.Column(
            gc_column_left, # use the left hand column layout
            key=("-GC_LEFT-"), # set the key for repacking
            expand_y=True, # expand to fill vertical space
            scrollable=True, # make the column scroallable
            vertical_scroll_only=True, # leave only the vertical scroll bar
            expand_x=True # expand to fill horizontal space
        ),
        sg.VerticalSeparator(), # separator between left and right
        sg.Column(
            gc_column_right, # use the right hand column layout
            key=("-GC_RIGHT-"), # set the key for repacking
            expand_y=True, # expand to fill vertical space
            expand_x=True # expand to fill horizontal space
        ),
    ],
]

# make the one layout for the whole window
frames = [
    [sg.Column(
        #title="", # no frame title, saves space
        layout=dc_layout, # this frame holds DC
        expand_x=True, # fill whole screen
        expand_y=True, # fill whole screen
        key="-DC_FRAME-" # key
    ),
    sg.Column(
        #title="", # no frame title, saves space
        layout=gc_layout, # this frame holds GC
        expand_x=True, # fill whole screen
        expand_y=True, # fill whole screen
        key="-GC_FRAME-", # key
        visible=False
    )]
]

main_layout = [[sg.Column(frames,expand_x=True,expand_y=True)]] # main layout




# ▄▄▄▄▄                                                    ▄▄▄▄    ▄                    ▄
# █   ▀█  ▄ ▄▄   ▄▄▄    ▄▄▄▄   ▄ ▄▄   ▄▄▄   ▄▄▄▄▄         █▀   ▀ ▄▄█▄▄   ▄▄▄    ▄ ▄▄  ▄▄█▄▄
# █▄▄▄█▀  █▀  ▀ █▀ ▀█  █▀ ▀█   █▀  ▀ ▀   █  █ █ █         ▀█▄▄▄    █    ▀   █   █▀  ▀   █
# █       █     █   █  █   █   █     ▄▀▀▀█  █ █ █             ▀█   █    ▄▀▀▀█   █       █
# █       █     ▀█▄█▀  ▀█▄▀█   █     ▀▄▄▀█  █ █ █         ▀▄▄▄█▀   ▀▄▄  ▀▄▄▀█   █       ▀▄▄
#                       ▄  █
#                        ▀▀



# create a socket using IPv4 and TCP
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# allow the socket to bind to a waiting address
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.settimeout(10)
# bind socket to loopback for testing
sock.bind(("127.0.0.2",65432))
# connect to the server (localhost currently for development)
sock.connect((HOST,PORT))

# start a thread to listen for notifications
notification_listener_thread = threading.Thread(target=notification_listener, name="notifications", args=())
notification_listener_thread.start()
# set flag allowing the listener to run
run_listener.set()

# create the window
window = sg.Window(
    "Direct Chats", # title of the window
    main_layout, # layout containing different frames
    size=(1050,592), # set the initial size
    element_padding=0, # padding to zero to save space
    margins=(0,0), # elements
    resizable=True, # window can be resized
    finalize=True # finalise to be able to access widgets
)

# set variables to dc widgets extracted from column elements using keys
column_left, column_right = window["-DC_LEFT-"].widget, window["-DC_RIGHT-"].widget
# use the repack function to pack the left column properly before the right
repack(column_left,{'fill':'y', 'expand':0, 'before':column_right})

# set variables to gc widgets extracted from column elements using keys
column_left, column_right = window["-GC_LEFT-"].widget, window["-GC_RIGHT-"].widget
# use the repack function to pack the left column properly before the right
repack(column_left,{'fill':'y', 'expand':0, 'before':column_right})

#bind Shift + Enter to add newline
window["-DIRECT_CHAT_INPUT-"].Widget.bind("<Shift-Return>", input_newline)
window["-TEST_GROUP_INPUT-"].Widget.bind("<Shift-Return>", input_newline)

# disable expansion of space for input boxes
wrapper = window["-GC_INPUT_WRAP-"].Widget
wrapper.pack_propagate(False)
wrapper.configure(height=50)
wrapper = window["-DC_INPUT_WRAP-"].Widget
wrapper.pack_propagate(False)
wrapper.configure(height=50)

# output all messages for the test group
# in future, this will be will be for all groups
update_chat_gui(0,"Test_Group")

# make sure the chat starts up-to-date
# in future, this will be will be for all groups
update_chat("Test_Group")

# loop to keep the window open as long as the program is running (main loop)
while True:

    # update output boxes to use new value of font_size
    window["-OUT_Test_Group-"].update(font=(None,font_size))
    window["-OUT_Test_Direct-"].update(font=(None,font_size))
    window["-FONT_INPUT_DC-"].update(value=str(font_size))
    window["-FONT_INPUT_GC-"].update(value=str(font_size))
    window["-DIRECT_CHAT_INPUT-"].update(font=(None,font_size))
    window["-TEST_GROUP_INPUT-"].update(font=(None,font_size))

    # check the window for any 'events' and assign them to variables
    # continuous reading keeps the window open
    event, values = window.Read()
    sg.Print(font_size)

    # block to do things based on events
    if event == sg.WIN_CLOSED:
        # if the window is closed, exit the loop, removing the window
        # this also prevents the program from attempting to read from a closed window
        break
    elif event == "Group Chats Page": # change page from dc to gc
        window["-GC_FRAME-"].update(visible=True) # reveal the gc frame
        window["-DC_FRAME-"].update(visible=False) # hide the dc frame

    elif event == "Direct Chats Page": # change page from gc to dc
        window["-DC_FRAME-"].update(visible=True) # reveal the dc frame
        window["-GC_FRAME-"].update(visible=False) # hide the gc frame

    elif event.startswith("-SEND_MESSAGE"): # send a message
        # clear the input boxes
        window["-DIRECT_CHAT_INPUT-"].update(value="")
        window["-TEST_GROUP_INPUT-"].update(value="")

        # write timestamp
        with open("./TU1-TIME.txt", "a", encoding="utf-8") as timeFile:
            timeFile.write("SEND: "+str(time.time())+"\n")

        # use values dict to get message and send the message
        send_message(values["-TEST_GROUP_INPUT-"],"Test_Group")

    # change font size
    elif event == "-SUBMIT_FONT_DC-" and validate_input(values["-FONT_INPUT_DC-"],"font_input"):
        font_size = values["-FONT_INPUT_DC-"]
        # update settings file with new font size
        settings["font_size"] = font_size

    # change font size
    elif event == "-SUBMIT_FONT_GC-" and validate_input(values["-FONT_INPUT_GC-"],"font_input"):
        font_size = values["-FONT_INPUT_GC-"]
        # update settings file with new font size
        settings["font_size"] = font_size

# close the window as the program ends
window.close()
# stop the listener and close the socket there
stop_listener.set()
sock.close()
