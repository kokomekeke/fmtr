
/////////////////////////////////////////////////////////////////////////////
function __SGX__CWaterfall__fileInputStream(file) {
  var instance = this;
  
  //! internal buffer
  var buffer = [];
  //! buffer position
  var bufferPosition = 0; 
  //! file position
  var filePosition = 0;
  //! remaining
  var remaining = file.size;
  

  /////////////////////////////////////////////////////////////////////////////
  //! blob to text array
  var blobToTextArray = function(blob) {
    var result = [];
    var i = 0;
    
    // create a new URI for blob
    var uri = URL.createObjectURL(blob);
    
    // create a new XMLHttpRequest object
    var xmlHTTPRequest = new XMLHttpRequest();
  
    // send 
    xmlHTTPRequest.open("GET", uri, false);
    xmlHTTPRequest.send();
    
    // revoke object URL
    URL.revokeObjectURL(uri);

    // copy blob content from response
    for (i = 0; i < xmlHTTPRequest.response.length; i++) {
      result[i] = xmlHTTPRequest.response[i];
    }
    
    return (result);
  } // blobToTextArray
  

  /////////////////////////////////////////////////////////////////////////////
  //! load buffer
  var loadBuffer = function() {
    var part = null;
    
    // reset internal buffer
    buffer = [];
    bufferPosition = 0;

    // read next part of file
    part = file.slice(filePosition, filePosition + 1024);  
    if (part.size > 0) {
      // increment file position
      filePosition = filePosition + part.size;
      
      // set internal buffer
      buffer = blobToTextArray(part);
    }
  } // loadBuffer


  /////////////////////////////////////////////////////////////////////////////
  //! read line
  this.readLine = function() {
    var result = null;
    var exit = false

    while ((exit == false) && (remaining > 0)) {
      if (result == null) {
        result = "";
      }
      
      if (bufferPosition == buffer.length) {
        loadBuffer();
      }
      
      if (buffer.length > 0) {
        switch (buffer[bufferPosition]) {
        case '\r' : {
          break;
        }
        case '\n' : {
          exit = true;
          break;
        }
        default : {
          result = result + buffer[bufferPosition];
          break;
        }
        }
        
        // increment buffer position
        bufferPosition = bufferPosition + 1;
        
        // decrement remaining
        remaining = remaining - 1;
      }
    }
    
    return (result);
  } // readLine


  /////////////////////////////////////////////////////////////////////////////
  //! get file size
  this.getFileSize = function() {
    return (file.size);
  } // getFileSize


  /////////////////////////////////////////////////////////////////////////////
  //! get position
  this.getPosition = function() {
    return (filePosition - (1024 - bufferPosition));
  } // getPosition


  /////////////////////////////////////////////////////////////////////////////
  //! set position
  this.setPosition = function(position) {
    buffer = [];
    bufferPosition = 0;
    filePosition = position;
    remaining = file.size - position;
  } // setPosition
  

  /////////////////////////////////////////////////////////////////////////////
  //! get progress value
  this.getProgressValue = function(offset = 0) {
    return ((Math.round(((filePosition - offset) * 100) / (file.size - offset)) * 100) / 100);
  } // getProgressValue 
} // __SGX__CWaterfall__fileInputStream
