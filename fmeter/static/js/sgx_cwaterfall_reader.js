
/////////////////////////////////////////////////////////////////////////////
function __SGX__CWaterfall__reader(plugin, stream) {
  var instance = this;
  
  //! data position
  var dataPosition = 0;
  //! running
  var running = true;
  
  
  /////////////////////////////////////////////////////////////////////////////
  //! process header
  this.processHeader = function() {
    var processed = false;
    var line = null;
    var info = {
      type: "N/A",
      location: "N/A",
      latitude: "N/A",
      longitude: "N/A",
      detector: "N/A",
      points: "N/A"
    };
    
    do {
      // read next line from input stream
      line = stream.readLine();
      if (line != null) {
        var parameters = line.split(": ");

        if (parameters.length == 1) {
          // set processed flag
          processed = true;
        } else {
          // parse parameters
          switch (parameters[0]) {
          case "Detector" : {
            info.detector = parameters[1];
            break;
          }
          case "Filetype" : {
            info.type = parameters[1];
            break;
          }
          case "LocationName" : {
            info.location = parameters[1];
            break;
          }
          case "Latitude" : {
            info.latitude = parameters[1];
            break;
          }
          case "Longitude" : {
            info.longitude = parameters[1];
            break;
          }
          case "No of values" : {
            $(plugin).sgxWaterfall("setScaleHorizontalQuantity", parseInt(parameters[1]));
            info.points = parseInt(parameters[1]);
            break;
          }
          case "Measure time" : {
            $(plugin).sgxWaterfall("setScaleVerticalQuantity", parseInt(parameters[1]));
            break;
          }
          case "Start frequency" : {
            $(plugin).sgxWaterfall("setScaleHorizontalMin", parseInt(parameters[1]));
            break;
          }
          case "Stop frequency" : {
            $(plugin).sgxWaterfall("setScaleHorizontalMax", parseInt(parameters[1]));
            break;
          }
          }
        }
      }
    } while ((processed == false) && (line != null));
    
    // set info
    $(plugin).sgxWaterfall("setDatasourceInfo", info);

    // save data position
    dataPosition = stream.getPosition();
  } // processHeader
  

  /////////////////////////////////////////////////////////////////////////////
  //! process next data
  this.processNextData = function() {
    var result = true;

    // read next line from input stream
    if (running == true) {    
      var line = stream.readLine();
      if (line != null) {
        // push data into plugin
        $(plugin).sgxWaterfall("push", JSON.parse("[" + line.substring(9) + "]"));
        
      } else {
        // clear result flag
        result = false;
      }
    }
    
    return (result);
  } // processNextData


  /////////////////////////////////////////////////////////////////////////////
  //! start
  this.start = function() {
    running = true;
  } // start
  

  /////////////////////////////////////////////////////////////////////////////
  //! stop
  this.stop = function() {
    running = false;
  } // stop


  /////////////////////////////////////////////////////////////////////////////
  //! get progress value (percent)
  this.getProgressValue = function() {
    return (stream.getProgressValue(dataPosition));
  } // getProgressValue 


  /////////////////////////////////////////////////////////////////////////////
  //! seek begin
  this.seekBegin = function() {
    stream.setPosition(dataPosition);
  } // seekBegin


  /////////////////////////////////////////////////////////////////////////////
  //! seek 
  this.seek = function(position) {
    if (position < dataPosition) {
      position = dataPosition;
    } else if (position > stream.getFileSize()) {
      position = stream.getFileSize();
    }
    
    // set position
    stream.setPosition(position);
    
    // read line
    stream.readLine();
  } // seekOffset


  /////////////////////////////////////////////////////////////////////////////
  //! seek offset (percent)
  this.seekOffset = function(offset) {
    this.seek(stream.getPosition() + Math.floor((offset / 100) * (stream.getFileSize() - dataPosition)));
  } // seekOffset

  /////////////////////////////////////////////////////////////////////////////
  //! seek position (percent)
  this.seekPosition = function(position) {
    this.seek(Math.floor((position / 100) * (stream.getFileSize() - dataPosition)));
  } // seekPosition
} // __SGX__CWaterfall__reader
