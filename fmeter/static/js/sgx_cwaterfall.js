
/////////////////////////////////////////////////////////////////////////////
(function($) {
  $.fn.extend({
    sgxWaterfall: function(action) {
      var args = arguments;

      //! default options
      var defaults = {
        /////////////////////////////////////////////////////////////////////////////
        // attributes       
        /////////////////////////////////////////////////////////////////////////////
        
        //! indicate running state
        running: false,
        //! width [get, set]
        width: 1024,
        //! height [get, set]
        height: 600,
        
        //! colors
        colors: {
          //! url
          url: null,
          //! method
          method: "get",

          //! background
          background: "#d0d070",
          //! data
          data: [
            "#000087", "#00008F", "#000097", "#00009F", "#0000A7", "#0000AF", "#0000B7", "#0000BF", "#0000C7", "#0000CF", 
            "#0000D7", "#0000DF", "#0000E7", "#0000EF", "#0000F7", "#0000FF", "#0007FF", "#000FFF", "#0017FF", "#001FFF", 
            "#0027FF", "#002FFF", "#0037FF", "#003FFF", "#0047FF", "#004FFF", "#0057FF", "#005FFF", "#0067FF", "#006FFF", 
            "#0077FF", "#007FFF", "#0087FF", "#008FFF", "#0097FF", "#009FFF", "#00A7FF", "#00AFFF", "#00B7FF", "#00BFFF", 
            "#00C7FF", "#00CFFF", "#00D7FF", "#00DFFF", "#00E7FF", "#00EFFF", "#00F7FF", "#00FFFF", "#07FFF7", "#0FFFEF", 
            "#17FFE7", "#1FFFDF", "#27FFD7", "#2FFFCF", "#37FFC7", "#3FFFBF", "#47FFB7", "#4FFFAF", "#57FFA7", "#5FFF9F", 
            "#67FF97", "#6FFF8F", "#77FF87", "#7FFF7F", "#87FF77", "#8FFF6F", "#97FF67", "#9FFF5F", "#A7FF57", "#AFFF4F", 
            "#B7FF47", "#BFFF3F", "#C7FF37", "#CFFF2F", "#D7FF27", "#DFFF1F", "#E7FF17", "#EFFF0F", "#F7FF07", "#FFFF00", 
            "#FFF700", "#FFEF00", "#FFE700", "#FFDF00", "#FFD700", "#FFCF00", "#FFC700", "#FFBF00", "#FFB700", "#FFAF00", 
            "#FFA700", "#FF9F00", "#FF9700", "#FF8F00", "#FF8700", "#FF7F00", "#FF7700", "#FF6F00", "#FF6700", "#FF5F00"
          ],          
        },
        
        //! datasource
        datasource: {
          //! type ("localfile")
          type: "localfile",
          //! format ("unknown")
          format: "format1",
          
          length: null,
          incoming: [],
          reader: null,
          info: null
        },          
        
        //! controllers
        controllers: {
          //! fileselector
          fileselector: {
            //! seek offset (percent)
            seek: 5,
            
            display: false,
            instance: null
          },

          //! gain
          gain: {
            //! display
            display: true,

            //! min
            min: 0,
            //! max
            max: 5,
            //! step
            step: 0.1,
            //! value
            value: 1,
            
            instance: null
          },
          
          //! offset
          offset: {
            //! display
            display: true,

            //! min
            min: -100,
            //! max
            max: 100,
            //! step
            step: 1,
            //! value
            value: 0,

            instance: null
          },

          //! resize
          resize: {
            //! display
            display: true,
            
            instance: null
          },

          //! scales
          scales: {
            //! horizontal scale
            horizontal: {
              //! display
              display: true,
              //! enabled
              enabled: true,

              //! fit
              fit: true,
              
              //! divider
              divider: {
                //! minor
                minor: 250,
                //! major (major has to be a multiply of minor)
                major: 500,
                //! precision
                precision: 1000
              },

              left: 0,
              top: 0,
              width: 0,
              height: 50,
              position: 0,

              quantity: 0,

              instance: null
            },
            //! vertical scale
            vertical: {
              //! display
              display: true,
              //! enabled
              enabled: true,

              //! fit
              fit: true,

              //! divider
              divider: {
                //! minor
                minor: 60,
                //! major (major has to be a multiply of minor)
                major: 300
              },

              left: 0,
              top: 0,
              width: 50,
              height: 0,
              
              quantity: 0,
              min: 0,
              max: 0,

              position: 0,
              instance: null
            }
          },
          
          waterfall: {
            //! pixel
            pixel: {
              //! width
              width: 1,
              //! height
              height: 1
            },

            left: 0,
            top: 0,
            width: 0,
            height: 0,            
          }
        },

        display: {
          active: {
            canvas: null,
            context: null
          },
          buffer: {
            canvas: null,
            context: null
          },
          pointer: {
            x: null,
            y: null
          }
        },
/*        
          scale: {
            horizontal: {
              min: null,
              max: null,
              division: {
                count: 24,
                precision: 1000,
                major: 4
              },
            },
            vertical: {
              min: null,
              max: null,
              division: {
                count: 60,
                precision: 10,
                major: 6
              },
            }
        
        profiler: {
          enabled: true,
          frames: 0,
          interval: 1
        },

*/
        //! on start event handler
        onReaderStart: function() {
        },
        //! on reader finished event handler
        onReaderFinished: function() {
        },
        //! on reader process event handler
        onReaderProcess: function() {
        }
      }

      //! methods
      var methods = {
        /////////////////////////////////////////////////////////////////////////////
        // private methods
        /////////////////////////////////////////////////////////////////////////////
        

        /////////////////////////////////////////////////////////////////////////////
        //! draw
        isPointerInRect: function(rect) {
          return ((this.options.display.pointer.x > rect.left) && (this.options.display.pointer.x < (rect.left + rect.width)) && (this.options.display.pointer.y > rect.top) && (this.options.display.pointer.y < (rect.top + rect.height)));
        }, // isPointerInRect
        
        
        /////////////////////////////////////////////////////////////////////////////
        //! draw
        draw: function() {
          if (this.options.datasource.length != null) {
            var context = this.options.display.buffer.context;
            var width = this.options.controllers.waterfall.pixel.width;
            var height = this.options.controllers.waterfall.pixel.height;

            // fit width to waterfall
            if (this.options.controllers.scales.horizontal.fit == true) {
              width = this.options.controllers.waterfall.width / this.options.datasource.length;
            }

            // fit height to waterfall
            if (this.options.controllers.scales.vertical.fit == true) {
              height = 1;
            }
            
            // draw waterfall
            if (this.options.datasource.incoming.length > 0) {             
              var offsetX = 0;
              var position = 0;

              // perform vertical scroll
              if ((this.options.controllers.waterfall.height - this.options.controllers.scales.vertical.position) < height) {
                var scroll = (this.options.controllers.scales.vertical.position + height) - this.options.controllers.waterfall.height;
                
                context.drawImage(this.options.display.active.canvas, this.options.controllers.waterfall.left, this.options.controllers.waterfall.top + scroll, this.options.controllers.waterfall.width, this.options.controllers.waterfall.height - scroll, this.options.controllers.waterfall.left, this.options.controllers.waterfall.top, this.options.controllers.waterfall.width, this.options.controllers.waterfall.height - scroll);
                this.options.controllers.scales.vertical.position = this.options.controllers.scales.vertical.position - scroll;
              }
              
              // set start position            
              position = Math.floor(((this.options.controllers.scales.horizontal.position / 100) * (this.options.datasource.length - (this.options.controllers.waterfall.width / width))));
              
              while (offsetX < this.options.controllers.waterfall.width) {
                var _width = width
                var value = 0;
                
                if ((position >= 0) && (position < this.options.datasource.length)) {
                  value = this.options.datasource.incoming[0][position];

                  // calculate gain and offset
                  value = (this.options.controllers.gain.value * value) + this.options.controllers.offset.value;

                  // set color
                  if (value > 0) {
                    value = 0;
                  } else if (value < -99) {
                    value = -99;
                  }
                  context.fillStyle = this.options.colors.data[99 + Math.ceil(value)];
                } else {
                  context.fillStyle = "#808080";
                }

                // clip right side
                if ((offsetX + _width) >= this.options.controllers.waterfall.width) {
                  _width = this.options.controllers.waterfall.width - offsetX;
                }
                // draw filled rectangle
                context.fillRect(this.options.controllers.waterfall.left + offsetX, this.options.controllers.waterfall.top + this.options.controllers.scales.vertical.position, _width, height);
                
                position = position + 1;
                offsetX = offsetX + _width;
              }

              // drop incoming data
              this.options.datasource.incoming.shift();

              // increment waterfall position
              this.options.controllers.scales.vertical.position = this.options.controllers.scales.vertical.position + height;
            }

            // draw vertical scale
            if (this.options.controllers.scales.vertical.enabled == true) {
              var i = 0;
              
              // calculate maximum based on quantity
              this.options.controllers.scales.vertical.max = (this.options.controllers.scales.vertical.quantity * this.options.controllers.waterfall.height) / height;
              
              // clear scale background
              context.fillStyle = $(this).css("background-color");
              context.fillRect(this.options.controllers.scales.vertical.left - 10, this.options.controllers.scales.vertical.top - 10, this.options.controllers.scales.vertical.width + 10, this.options.controllers.scales.vertical.height + 10 + 10);

              // setup context
              context.font = "10px Arial";
              context.strokeStyle = "#404000";
              context.fillStyle = "#404000";
              context.lineWidth = 1;

              // draw pointer
              if (methods.isPointerInRect.call(this, this.options.controllers.waterfall) == true) {
                context.beginPath();
                context.moveTo(this.options.controllers.scales.vertical.left + 10, this.options.display.pointer.y);
                context.lineTo(this.options.controllers.scales.vertical.left + 45, this.options.display.pointer.y);
                context.stroke();
              }

              // draw vertical scale
              context.beginPath();
              context.moveTo(this.options.controllers.scales.vertical.left + 45, this.options.controllers.scales.vertical.top);
              context.lineTo(this.options.controllers.scales.vertical.left + 45, this.options.controllers.scales.vertical.top + this.options.controllers.scales.vertical.position);
              
              i = 0;
              while (i < this.options.controllers.scales.vertical.max) {
                var position = this.options.controllers.scales.vertical.position - 1 - ((this.options.controllers.waterfall.height) * (i / this.options.controllers.scales.vertical.max))
                var position = this.options.controllers.scales.vertical.position - 1 - ((this.options.controllers.waterfall.height) * (i / this.options.controllers.scales.vertical.max))

                if ((i % this.options.controllers.scales.vertical.divider.major) == 0) {
                  context.moveTo(this.options.controllers.scales.vertical.left + 45, this.options.controllers.scales.vertical.top + position);
                  context.lineTo(this.options.controllers.scales.vertical.left + 30, this.options.controllers.scales.vertical.top + position);
                  
                  context.fillText(i, this.options.controllers.scales.vertical.left + 5 + 20 - context.measureText(i).width, this.options.controllers.scales.vertical.top + position + 3);
                } else if ((i % this.options.controllers.scales.vertical.divider.minor) == 0) {
                  context.moveTo(this.options.controllers.scales.vertical.left + 45, this.options.controllers.scales.vertical.top + position);
                  context.lineTo(this.options.controllers.scales.vertical.left + 35, this.options.controllers.scales.vertical.top + position);
                }
                
                i = i + this.options.controllers.scales.vertical.divider.minor;
              }
              context.stroke();
            }

            // draw horizontal scale
            if (this.options.controllers.scales.horizontal.enabled == true) {
              var i = 0;
              var first = true;
              var position = 0;

              // clear scale background
              context.fillStyle = $(this).css("background-color");
              context.fillRect(this.options.controllers.scales.horizontal.left - 10, this.options.controllers.scales.horizontal.top, this.options.controllers.scales.horizontal.width + 20, this.options.controllers.scales.horizontal.height + 10);

              // setup context
              context.font = "10px Arial";
              context.strokeStyle = "#404000";
              context.fillStyle = "#404000";
              context.lineWidth = 1;
              
              // draw pointer
              if (methods.isPointerInRect.call(this, this.options.controllers.waterfall) == true) {
                context.beginPath();
                context.moveTo(this.options.display.pointer.x, this.options.controllers.scales.horizontal.top + 5);
                context.lineTo(this.options.display.pointer.x, this.options.controllers.scales.horizontal.top + 40);
                context.stroke();
              }

              // draw horizontal scale
              context.beginPath();
              context.moveTo(this.options.controllers.scales.horizontal.left, this.options.controllers.scales.horizontal.top + 5);
              context.lineTo(this.options.controllers.scales.horizontal.left + this.options.controllers.scales.horizontal.width, this.options.controllers.scales.horizontal.top + 5);

              // set start position            
              i = this.options.controllers.scales.horizontal.min;
              while (i <= this.options.controllers.scales.horizontal.max) {
                position = (((this.options.controllers.scales.horizontal.position / 100) * (this.options.datasource.length - (this.options.controllers.waterfall.width / width))) / this.options.datasource.length) * (this.options.controllers.scales.horizontal.max - this.options.controllers.scales.horizontal.min);
                position = ((i - this.options.controllers.scales.horizontal.min - position) / (this.options.controllers.scales.horizontal.max - this.options.controllers.scales.horizontal.min)) * (this.options.datasource.length * width);
                position = Math.ceil(position);

                if ((position >= 0) && (position <= this.options.controllers.scales.horizontal.width)) {
                  if ((i % this.options.controllers.scales.horizontal.divider.major) == 0) {
                    var text = Math.round((i / 1000000) * this.options.controllers.scales.horizontal.divider.precision) / this.options.controllers.scales.horizontal.divider.precision;
                    context.moveTo(this.options.controllers.scales.horizontal.left + position, this.options.controllers.scales.horizontal.top + 5);
                    context.lineTo(this.options.controllers.scales.horizontal.left + position, this.options.controllers.scales.horizontal.top + 20);
                    context.fillText(text, this.options.controllers.scales.horizontal.left + position - (context.measureText(text).width / 2), this.options.controllers.scales.horizontal.top + 35);
                    first = false;
                  } else if ((i % this.options.controllers.scales.horizontal.divider.minor) == 0) {
                    context.moveTo(this.options.controllers.scales.horizontal.left + position, this.options.controllers.scales.horizontal.top + 5);
                    context.lineTo(this.options.controllers.scales.horizontal.left + position, this.options.controllers.scales.horizontal.top + 15);
                    first = false;
                  }
                }
                
                if (first == true) {
                  i = i + 1;
                } else {
                  i = i + this.options.controllers.scales.horizontal.divider.minor;
                }
              }
              context.stroke();
            }
            
            if (this.options.datasource.info != null) {
              var text = "type: " + this.options.datasource.info.type + ", " +
                "location: " + this.options.datasource.info.location + " (" +
                this.options.datasource.info.latitude + ", " +
                this.options.datasource.info.longitude + "), " +
                "detector: " + this.options.datasource.info.detector + ", " +
                "points: " + this.options.datasource.info.points;
              
              context.fillStyle = $(this).css("background-color");
              context.fillRect(0, 0, this.options.display.active.canvas.width, 20);

              // setup context
              context.font = "10px Arial";
              context.fillStyle = "#404000";

              // fill text              
              context.fillText(text, this.options.controllers.scales.horizontal.left + 5, 15);
            }

            // refresh active canvas
            this.options.display.active.context.drawImage(this.options.display.buffer.canvas, 0, 0);
          } else {
            // clear active canvas
            this.options.display.active.context.clearRect(0, 0, this.options.display.active.canvas.width, this.options.display.active.canvas.height);
          }
          
        }, // draw


        /////////////////////////////////////////////////////////////////////////////
        //! execute
        execute: function() {
          if ((this.options.datasource.reader != null) && (this.options.datasource.incoming.length == 0)) {
            var result = null;

            // process next data
            result = this.options.datasource.reader.processNextData();
            
            // call event handlers
            if (result == true) {
              if (this.options.onReaderProcess != null) {
                // call on reader process event handler
                this.options.onReaderProcess.call(this);
              }
            } else {
              if (this.options.onReaderFinished != null) {
                // call on reader finished event handler
                this.options.onReaderFinished.call(this);
                
                // stop reader
                this.options.datasource.reader.stop();
              }
            }
          }
        }, // execute
        

        /////////////////////////////////////////////////////////////////////////////
        // public methods
        /////////////////////////////////////////////////////////////////////////////

        /////////////////////////////////////////////////////////////////////////////
        //! constructor
        construct: function(options) {
          var instance = this;

          // first call of constructor
          if (this.options == null) {
            // set options based on default options
            this.options = $.extend({}, defaults);
          }
          
          // PARSE OPTIONS
          
          if ((options == null) || (typeof options === "object")) {
            // parse width            
            if (options.width != null) {
              this.options.width = options.width;
            }
            
            // parse height
            if (options.height != null) {
              this.options.height = options.height;
            }
            
            // parse colors
            if (options.colors != null) {
              if (options.colors.url != null) {
                this.options.colors.url = options.colors.url;
              }
              if (options.colors.method != null) {
                this.options.colors.method = options.colors.method;
              }
              if (options.colors.data != null) {
                this.options.colors.data = options.colors.data;
              }
            }
            
            // parse datasource
            if (options.datasource != null) {
              if (options.datasource.type != null) {
                this.options.datasource.type = options.datasource.type;
              }
              if (options.datasource.format != null) {
                this.options.datasource.format = options.datasource.format;
              }
            }
            
            // parse controllers
            if (options.controllers != null) {
              // parse fileselector controller
              if (options.controllers.fileselector != null) {
                if (options.controllers.fileselector.display != null) {
                  this.options.controllers.fileselector.display = options.controllers.fileselector.display;
                }
              }

              // parse gain controllers
              if (options.controllers.gain != null) {
                if (options.controllers.gain.display != null) {
                  this.options.controllers.gain.display = options.controllers.gain.display;
                }
                
                if (options.controllers.gain.min != null) {
                  this.options.controllers.gain.min = options.controllers.gain.min;
                }
                if (options.controllers.gain.max != null) {
                  this.options.controllers.gain.max = options.controllers.gain.max;
                }
                if (options.controllers.gain.step != null) {
                  this.options.controllers.gain.step = options.controllers.gain.step;
                }
                if (options.controllers.gain.value != null) {
                  this.options.controllers.gain.value = options.controllers.gain.value;
                }
              }

              // parse offset controller
              if (options.controllers.offset != null) {
                if (options.controllers.offset.display != null) {
                  this.options.controllers.offset.display = options.controllers.offset.display;
                }

                if (options.controllers.offset.min != null) {
                  this.options.controllers.offset.min = options.controllers.offset.min;
                }
                if (options.controllers.offset.max != null) {
                  this.options.controllers.offset.max = options.controllers.offset.max;
                }
                if (options.controllers.offset.step != null) {
                  this.options.controllers.offset.step = options.controllers.offset.step;
                }
                if (options.controllers.offset.value != null) {
                  this.options.controllers.offset.value = options.controllers.offset.value;
                }
              }

              // parse resize controller
              if (options.controllers.resize != null) {
                if (options.controllers.resize.display != null) {
                  this.options.controllers.resize.display = options.controllers.resize.display;
                }
              }

              // parse scales
              if (options.controllers.scales != null) {
                // parse horizontal scale
                if (options.controllers.scales.horizontal != null) {
                  if (options.controllers.scales.horizontal.display != null) {
                    this.options.controllers.scales.horizontal.display = options.controllers.scales.horizontal.display;
                  }
                  if (options.controllers.scales.horizontal.enabled != null) {
                    this.options.controllers.scales.horizontal.enabled = options.controllers.scales.horizontal.enabled;
                  }
                  if (options.controllers.scales.horizontal.fit != null) {
                    this.options.controllers.scales.horizontal.fit = options.controllers.scales.horizontal.fit;
                  }
                  if (options.controllers.scales.horizontal.divider != null) {
                    if (options.controllers.scales.horizontal.divider.minor != null) {
                      this.options.controllers.scales.horizontal.divider.minor = options.controllers.scales.horizontal.divider.minor;
                    }
                    if (options.controllers.scales.horizontal.divider.major != null) {
                      this.options.controllers.scales.horizontal.divider.major = options.controllers.scales.horizontal.divider.major;
                    }
                    if (options.controllers.scales.horizontal.divider.precision != null) {
                      this.options.controllers.scales.horizontal.divider.precision = options.controllers.scales.horizontal.divider.precision;
                    }
                  }
                }

                // parse vertical scale
                if (options.controllers.scales.vertical != null) {
                  if (options.controllers.scales.vertical.display != null) {
                    this.options.controllers.scales.vertical.display = options.controllers.scales.vertical.display;
                  }
                  if (options.controllers.scales.vertical.enabled != null) {
                    this.options.controllers.scales.vertical.enabled = options.controllers.scales.vertical.enabled;
                  }
                  if (options.controllers.scales.vertical.fit != null) {
                    this.options.controllers.scales.vertical.fit = options.controllers.scales.vertical.fit;
                  }
                  if (options.controllers.scales.vertical.divider != null) {
                    if (options.controllers.scales.vertical.divider.minor != null) {
                      this.options.controllers.scales.vertical.divider.minor = options.controllers.scales.vertical.divider.minor;
                    }
                    if (options.controllers.scales.vertical.divider.major != null) {
                      this.options.controllers.scales.vertical.divider.major = options.controllers.scales.vertical.divider.major;
                    }
                  }
                }
              }
              
              // parse waterfall
              if (options.controllers.waterfall != null) {
                if (options.controllers.waterfall.pixel != null) {
                  if (options.controllers.waterfall.pixel.width != null) {
                    this.options.controllers.waterfall.pixel.width = options.controllers.waterfall.pixel.width;
                  }
                  if (options.controllers.waterfall.pixel.height != null) {
                    this.options.controllers.waterfall.pixel.height = options.controllers.waterfall.pixel.height;
                  }
                }
              }
            }           
          }

          // SETUP COLORS
          
          // read colors from URL          
          if (this.options.colors.url != null) {
            $.ajax({
              type: "json",
              url: this.options.colors.url,
              method: "get",
              async: false,
              success: function(data) {
                instance.options.colors.data = JSON.parse(data);
              }
            });
          }
          
          // SETUP DATASOURCE

          // enable file selector controller
          switch (this.options.datasource.type) {
          case "localfile" : {
            this.options.controllers.fileselector.display = true;
            break;
          }          
          }

          // SETUP DISPLAY
          
          // set plugin width
          $(this).css("width", this.options.width);

          // setup "active" canvas
          if (this.options.display.active.canvas == null) {
            var elements = "<canvas id=\"active\" width=\"" + this.options.width + "\" height=\"" + this.options.height + "\"></canvas>";

            // create a new "active" canvas
            $(this).append(elements);
            this.options.display.active.canvas = $(this).find("#active")[0];
            this.options.display.active.context = this.options.display.active.canvas.getContext("2d");
            
            $(this.options.display.active.canvas).mousemove(function(event) {
              var rect = this.getBoundingClientRect();
              instance.options.display.pointer.x = Math.floor(event.clientX - rect.left);
              instance.options.display.pointer.y = Math.floor(event.clientY - rect.top);
            });

            $(this.options.display.active.canvas).mouseout(function(event) {
              instance.options.display.pointer.x = null;
              instance.options.display.pointer.y = null;
            });
          } else {
            // modify width and height
            $(this).find("#active").attr("width", this.options.width).attr("height", this.options.height);
          }

          // setup "buffer" canvas
          if (this.options.display.buffer.canvas == null) {
            var elements = "<canvas id=\"buffer\" width=\"" + this.options.width + "\" height=\"" + this.options.height + "\" style=\"display: none;\"></canvas>";

            // create a new "buffer" canvas
            $(this).append(elements);
            this.options.display.buffer.canvas = $(this).find("#buffer")[0];
            this.options.display.buffer.context = this.options.display.buffer.canvas.getContext("2d");
            
          } else {
            // modify width and height
            $(this).find("#buffer").attr("width", this.options.width).attr("height", this.options.height);
          }
          
          // SETUP CONTROLLERS
          var controllerValueWidth = this.options.width - 100;
          
          // setup fileselector controller
          if (this.options.controllers.fileselector.display == true) {
            if (this.options.controllers.fileselector.instance == null) {
              var elements = "<div id=\"fileselector\" class=\"controller\">" +
                  "<div class=\"element\">" +
                    "<div id=\"content\" class=\"content\" style=\"width: " + (controllerValueWidth + 100) + "\">" +
                      "<input id=\"progress\" class=\"easyui-slider\"><div class=\"toolbar\">" +
                      "<input id=\"begin\" type=\"button\" disabled value=\"|<\">" +
                      "<input id=\"rewind\" type=\"button\" disabled value=\"<<\">" +
                      "<input id=\"play\" type=\"button\" disabled value=\">\" style=\"width: 30px;\">" +
                      "<input id=\"pause\" type=\"button\" disabled value=\"||\" style=\"display: none; width: 30px;\">" +
                      "<input id=\"forward\" type=\"button\" disabled value=\">>\">" +
                      "<input id=\"input\" type=\"file\">" +
                    "</div>" +
                  "</div>" +
                "</div>";
                 
              // create a new fileselector controller
              $(this).append(elements);
              this.options.controllers.fileselector.instance = $(this).find("#fileselector.controller");
              
              // initialize slider
              this.options.controllers.fileselector.instance.find("#content #progress").slider({
                disabled: true,
                min: 0,
                max: 100,
                step: 1,
                value: 0,
                showTip: true, 
                onChange: function(value, oldValue) {
                  if (instance.options.datasource.reader != null) {
                    instance.options.datasource.reader.seekPosition(value);
                    instance.options.onReaderProcess.call(instance);
                  }
                }
              });
              
              // add onchange handler to input
              this.options.controllers.fileselector.instance.find("#content #input").off("change").change(function() {
                var input = instance.options.controllers.fileselector.instance.find("#input")[0];
                
                if (input.files.length == 1) {
                  // create a new file input stream
                  var stream = new __SGX__CWaterfall__fileInputStream(input.files[0]);

                  // create a new reader
                  switch (instance.options.datasource.format) {
                  case "format1" : {
                    instance.options.datasource.reader = new __SGX__CWaterfall__reader(instance, stream);
                    break;
                  }
                  default : {
                    // drop reader
                    instance.options.datasource.reader = null;
                    instance.options.datasource.length = null;

                    console.log("ERROR > unsupported datasource format!");
                    break;
                  }
                  }
                  
                  if (instance.options.datasource.reader != null) {
                    // clear datasource
                    methods.clear.call(instance);
                    
                    // process header
                    instance.options.datasource.reader.processHeader();
                    
                    // call on reader start event handler
                    instance.options.onReaderStart.call(instance);
                  }
                  
                  instance.options.controllers.fileselector.instance.find("#content #progress").slider("enable").slider("setValue", 0);
                  instance.options.controllers.fileselector.instance.find("#content #begin").prop("disabled", false);
                  instance.options.controllers.fileselector.instance.find("#content #rewind").prop("disabled", false);
                  instance.options.controllers.fileselector.instance.find("#content #play").prop("disabled", true).hide();
                  instance.options.controllers.fileselector.instance.find("#content #pause").prop("disabled", false).show();
                  instance.options.controllers.fileselector.instance.find("#content #forward").prop("disabled", false);
                } else {
                  // drop reader
                  instance.options.datasource.reader = null;
                  instance.options.datasource.length = null;
                  
                  instance.options.controllers.fileselector.instance.find("#content #progress").slider("disable").slider("setValue", 0);
                  instance.options.controllers.fileselector.instance.find("#content #begin").prop("disabled", true);
                  instance.options.controllers.fileselector.instance.find("#content #rewind").prop("disabled", true);
                  instance.options.controllers.fileselector.instance.find("#content #play").prop("disabled", true).show();
                  instance.options.controllers.fileselector.instance.find("#content #pause").prop("disabled", true).hide();
                  instance.options.controllers.fileselector.instance.find("#content #forward").prop("disabled", true);
                }                
              });

              // add onclick handler to begin
              this.options.controllers.fileselector.instance.find("#content #begin").off("click").click(function() {
                instance.options.datasource.reader.seekBegin();
                instance.options.onReaderProcess.call(instance);
              });

              // add onclick handler to rewind
              this.options.controllers.fileselector.instance.find("#content #rewind").off("click").click(function() {
                instance.options.datasource.reader.seekOffset(-1 * instance.options.controllers.fileselector.seek);
                instance.options.onReaderProcess.call(instance);
              });

              // add onclick handler to play
              this.options.controllers.fileselector.instance.find("#content #play").off("click").click(function() {
                instance.options.datasource.reader.start();
                instance.options.controllers.fileselector.instance.find("#content #play").prop("disabled", true).hide();
                instance.options.controllers.fileselector.instance.find("#content #pause").prop("disabled", false).show();
              });

              // add onclick handler to pause
              this.options.controllers.fileselector.instance.find("#content #pause").off("click").click(function() {
                instance.options.datasource.reader.stop();
                instance.options.controllers.fileselector.instance.find("#content #play").prop("disabled", false).show();
                instance.options.controllers.fileselector.instance.find("#content #pause").prop("disabled", true).hide();
              });
              
              // add onclick handler to forward
              this.options.controllers.fileselector.instance.find("#content #forward").off("click").click(function() {
                instance.options.datasource.reader.seekOffset(instance.options.controllers.fileselector.seek);
                instance.options.onReaderProcess.call(instance);
              });

              // set reader process event handler
              this.options.onReaderProcess = function() {
                instance.options.controllers.fileselector.instance.find("#content #progress").slider("setValue", instance.options.datasource.reader.getProgressValue());
              }                

              // set reader finsihed event handler
              this.options.onReaderFinished = function() {
                // seek reader to begin
                instance.options.datasource.reader.seekBegin();

                instance.options.onReaderProcess.call(instance);
                instance.options.controllers.fileselector.instance.find("#content #play").prop("disabled", false).show();
                instance.options.controllers.fileselector.instance.find("#content #pause").prop("disabled", true).hide();
              }                
            } else {
              $(this).find("#fileselector.controller #content").css("width", controllerValueWidth + 100);
            }
          }

          // setup gain controller
          if (this.options.controllers.gain.display == true) {
            if (this.options.controllers.gain.instance == null) {
              var elements = "<div id=\"gain\" class=\"controller\">" + 
                  "<div class=\"element\">" +
                    "<div class=\"caption\">gain</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"gain\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                "</div>";

                // create a new gain controller
              $(this).append(elements);
              this.options.controllers.gain.instance = $(this).find("#gain.controller");
              
              // initialize slider
              this.options.controllers.gain.instance.find("#content #gain").slider({
                min: this.options.controllers.gain.min * 10,
                max: this.options.controllers.gain.max * 10,
                step: this.options.controllers.gain.step * 10,
                value: this.options.controllers.gain.value * 10,
                showTip: true, 
                tipFormatter: function(value) {
                  return (value / 10);
                },
                onChange: function(value, oldValue) {
                  instance.options.controllers.gain.value = value / 10;
                }
              });
            } else {
              this.options.controllers.gain.instance.find("#content").css("width", controllerValueWidth);
              this.options.controllers.gain.instance.find("#content #gain").slider("setValue", this.options.controllers.gain.instance.find("#content #gain").slider("getValue"));
            }
          }

          // setup offset controller
          if (this.options.controllers.offset.display == true) {
            if (this.options.controllers.offset.instance == null) {
              var elements = "<div id=\"offset\" class=\"controller\">" + 
                  "<div class=\"element\">" +
                    "<div class=\"caption\">offset</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"offset\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                "</div>";

                // create a new offset controller
              $(this).append(elements);
              this.options.controllers.offset.instance = $(this).find("#offset.controller");
              
              // initialize slider
              this.options.controllers.offset.instance.find("#content #offset").slider({
                min: this.options.controllers.offset.min,
                max: this.options.controllers.offset.max,
                step: this.options.controllers.offset.step,
                value: this.options.controllers.offset.value,
                showTip: true, 
                onChange: function(value, oldValue) {
                  instance.options.controllers.offset.value = value;
                }
              });
            } else {
              this.options.controllers.offset.instance.find("#content").css("width", controllerValueWidth);
              this.options.controllers.offset.instance.find("#content #offset").slider("setValue", this.options.controllers.offset.instance.find("#content #offset").slider("getValue"));
            }
          }

          // setup horizontal scale controller
          if (this.options.controllers.scales.horizontal.display == true) {
            if (this.options.controllers.scales.horizontal.instance == null) {
              var elements = "<div id=\"horizontal\" class=\"controller\">" + 
                  "<div class=\"title\">horizontal scale</div>" + 
                  "<div class=\"element\">" +
                    "<div class=\"caption\">show</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"enabled\" class=\"easyui-switchbutton\"></div>" + 
                  "</div>" +
                  "<div class=\"element\">" +
                    "<div class=\"caption\">fit</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"fit\" class=\"easyui-switchbutton\"></div>" + 
                  "</div>" +
                  "<div id=\"position\" class=\"element\" style=\"display: " + ((instance.options.controllers.scales.horizontal.fit == true) ? "none" : "block") + ";\">" +
                    "<div class=\"caption\">position</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"position\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                  "<div id=\"pixel_width\" class=\"element\" style=\"display: " + ((instance.options.controllers.scales.horizontal.fit == true) ? "none" : "block") + ";\">" +
                    "<div class=\"caption\">pixel width</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"pixel_width\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                "</div>";
              
              // create a new horizontal scale controller
              $(this).append(elements);
              this.options.controllers.scales.horizontal.instance = $(this).find("#horizontal.controller");

              // initialize enabled switchbutton
              this.options.controllers.scales.horizontal.instance.find("#content #enabled").switchbutton({
                checked: this.options.controllers.scales.horizontal.enabled,
                onChange: function(value) {
                  methods.setScaleHorizontalEnabled.call(instance, value);
                }
              });

              // initialize fit switchbutton
              this.options.controllers.scales.horizontal.instance.find("#content #fit").switchbutton({
                checked: this.options.controllers.scales.horizontal.fit,
                onChange: function(value) {
                  methods.setScaleHorizontalFit.call(instance, value);
                  if (value == true) {
                    instance.options.controllers.scales.horizontal.position = 0;
                    instance.options.controllers.scales.horizontal.instance.find("#position.element").fadeOut();
                    instance.options.controllers.scales.horizontal.instance.find("#pixel_width.element").fadeOut();
                  } else {
                    instance.options.controllers.scales.horizontal.position = instance.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider("getValue");
                    instance.options.controllers.scales.horizontal.instance.find("#position.element").fadeIn();
                    instance.options.controllers.scales.horizontal.instance.find("#pixel_width.element").fadeIn();
                    instance.options.controllers.scales.horizontal.instance.find("#content #position").slider("setValue", instance.options.controllers.scales.horizontal.instance.find("#content #position").slider("getValue"));
                    instance.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider("setValue", instance.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider("getValue"));
                  }
                }
              });

              // initialize position slider
              this.options.controllers.scales.horizontal.instance.find("#content #position").slider({
                min: 0,
                max: 100,
                step: 1,
                value: this.options.controllers.scales.horizontal.position,
                onChange: function(value, oldValue) {                    
                  instance.options.controllers.scales.horizontal.position = value;
                }
              });

              // initialize pixel width slider
              this.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider({
                min: 1,
                max: 100,
                step: 1,
                value: this.options.controllers.waterfall.pixel.width * 10,
                showTip: true, 
                tipFormatter: function(value) {
                  return (value / 10);
                },
                onChange: function(value, oldValue) {                    
                  methods.setWaterfallPixelWidth.call(instance, value / 10);
                }
              });
            } else {
              this.options.controllers.scales.horizontal.instance.find("#content").css("width", controllerValueWidth);
              this.options.controllers.scales.horizontal.instance.find("#content #position").slider("setValue", this.options.controllers.scales.horizontal.instance.find("#content #position").slider("getValue"));
              this.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider("setValue", this.options.controllers.scales.horizontal.instance.find("#content #pixel_width").slider("getValue"));
            }
          }

          // setup vertical scale controller
          if (this.options.controllers.scales.vertical.display == true) {
            if (this.options.controllers.scales.vertical.instance == null) {
              var elements = "<div id=\"vertical\" class=\"controller\">" + 
                  "<div class=\"title\">vertical scale</div>" + 
                  "<div class=\"element\">" +
                    "<div class=\"caption\">show</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"enabled\" class=\"easyui-switchbutton\"></div>" + 
                  "</div>" +
                  "<div class=\"element\">" +
                    "<div class=\"caption\">fit</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"fit\" class=\"easyui-switchbutton\"></div>" + 
                  "</div>" +
                  "<div id=\"pixel_height\" class=\"element\" style=\"display: " + ((instance.options.controllers.scales.vertical.fit == true) ? "none" : "block") + ";\">" +
                    "<div class=\"caption\">pixel height</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"pixel_height\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                "</div>";
              
              // create a new vertical scale controller
              $(this).append(elements);
              this.options.controllers.scales.vertical.instance = $(this).find("#vertical.controller");

              // initialize enabled switchbutton
              this.options.controllers.scales.vertical.instance.find("#content #enabled").switchbutton({
                checked: this.options.controllers.scales.vertical.enabled,
                onChange: function(value) {
                  methods.setScaleVerticalEnabled.call(instance, value);
                }
              });

              // initialize fit switchbutton
              this.options.controllers.scales.vertical.instance.find("#content #fit").switchbutton({
                checked: this.options.controllers.scales.vertical.fit,
                onChange: function(value) {
                  methods.setScaleVerticalFit.call(instance, value);
                  if (value == true) {
                    instance.options.controllers.scales.vertical.instance.find("#pixel_height.element").fadeOut();
                  } else {
                    instance.options.controllers.scales.vertical.instance.find("#pixel_height.element").fadeIn();
                    instance.options.controllers.scales.vertical.instance.find("#content #pixel_height").slider("setValue", instance.options.controllers.scales.vertical.instance.find("#content #pixel_height").slider("getValue"));
                  }
                }
              });

              // initialize pixel height slider
              this.options.controllers.scales.vertical.instance.find("#content #pixel_height").slider({
                min: 1,
                max: 100,
                step: 1,
                value: this.options.controllers.waterfall.pixel.height * 10,
                showTip: true, 
                tipFormatter: function(value) {
                  return (value / 10);
                },
                onChange: function(value, oldValue) {                    
                  methods.setWaterfallPixelHeight.call(instance, value / 10);
                }
              });
            } else {
              this.options.controllers.scales.vertical.instance.find("#content").css("width", controllerValueWidth);
              this.options.controllers.scales.vertical.instance.find("#content #pixel_height").slider("setValue", this.options.controllers.scales.vertical.instance.find("#content #pixel_height").slider("getValue"));
            }
          }

          // setup resize controller
          if (this.options.controllers.resize.display == true) {
            if (this.options.controllers.resize.instance == null) {
              var elements = "<div id=\"resize\" class=\"controller\">" + 
                  "<div class=\"element\">" +
                    "<div class=\"caption\">resize</div>" + 
                    "<div id=\"content\" class=\"content\" style=\"width: " + controllerValueWidth + "\">" + 
                      "<input id=\"resize\" class=\"easyui-slider\">" + 
                    "</div>" + 
                  "</div>" +
                "</div>";

              // create a new resize controller
              $(this).append(elements);
              this.options.controllers.resize.instance = $(this).find("#resize.controller");
              
              // initialize resize slider
              this.options.controllers.resize.instance.find("#content #resize").slider({
                min: 240,
                max: 1980,
                step: 4,
                value: this.options.width,
                showTip: true, 
                onChange: function(value, oldValue) {
                  methods.setWidth.call(instance, value);
                  methods.setHeight.call(instance, (value / 4) * 3);
                }
              });
            } else {
              this.options.controllers.resize.instance.find("#content").css("width", controllerValueWidth);
              this.options.controllers.resize.instance.find("#content #resize").slider("setValue", this.options.width);
            }
          }

          // SETUP SCALES

          // calculate horizontal scale position and size
          if (this.options.controllers.scales.horizontal.enabled == true) {
            if (this.options.controllers.scales.vertical.enabled == true) {
              this.options.controllers.scales.horizontal.left = 10 + this.options.controllers.scales.vertical.width; 
              this.options.controllers.scales.horizontal.width = this.options.width - this.options.controllers.scales.vertical.width - 20; 
            } else {
              this.options.controllers.scales.horizontal.left = 10; 
              this.options.controllers.scales.horizontal.width = this.options.width - 20; 
            }
            this.options.controllers.scales.horizontal.top = this.options.height - this.options.controllers.scales.horizontal.height - 10;
          }

          // reset vertical position
          this.options.controllers.scales.vertical.position = 0;
          
          // calculate vertical scale position and size
          if (this.options.controllers.scales.vertical.enabled == true) {
            this.options.controllers.scales.vertical.left = 10; 
            this.options.controllers.scales.vertical.top = 20; 
            if (this.options.controllers.scales.horizontal.enabled == true) {
              this.options.controllers.scales.vertical.height = this.options.height - this.options.controllers.scales.horizontal.height - 10 - 20; 
            } else {
              this.options.controllers.scales.vertical.height = this.options.height - 10 -20; 
            }
          }

          // SETUP WATERFALL
          
          // calculate waterfall position and size
          if (this.options.controllers.scales.vertical.enabled == true) {
            this.options.controllers.waterfall.left = 10 + this.options.controllers.scales.vertical.width;
            this.options.controllers.waterfall.width = this.options.width - this.options.controllers.scales.vertical.width - 20;
          } else {
            this.options.controllers.waterfall.left = 10;
            this.options.controllers.waterfall.width = this.options.width - 20;
          }
          this.options.controllers.waterfall.top = 20;
          if (this.options.controllers.scales.horizontal.enabled == true) {
            this.options.controllers.waterfall.height = this.options.height - this.options.controllers.scales.horizontal.height - 10 - 20;
          } else {
            this.options.controllers.waterfall.height = this.options.height - 10 - 20;
          }         
          
          // draw widget
          methods.draw.call(this);

          // start or stop plugin
          if (options.running != null) {
            if (options.running == true) {
              methods.start.call(this);
            } else {
              methods.stop.call(this);
            }
          }
        }, // construct


        /////////////////////////////////////////////////////////////////////////////
        //! get options
        options: function() {
          return (this.options);
        }, // options


        /////////////////////////////////////////////////////////////////////////////
        //! get width
        getWidth: function() {
           return (this.options.width);
        }, // getWidth


        /////////////////////////////////////////////////////////////////////////////
        //! set width
        setWidth: function(value) {
          methods.construct.call(this, {
            width: value
          });
        }, // setWidth


        /////////////////////////////////////////////////////////////////////////////
        //! get height
        getHeight: function() {
           return (this.options.height);
        }, // getHeight


        /////////////////////////////////////////////////////////////////////////////
        //! set height
        setHeight: function(value) {
          methods.construct.call(this, {
            height: value
          });
        }, // setHeight


        /////////////////////////////////////////////////////////////////////////////
        //! set datasource info
        setDatasourceInfo: function(value) {
          this.options.datasource.info = value;
        }, // setDatasourceInfo


        /////////////////////////////////////////////////////////////////////////////
        //! set horizontal scale enabled
        setScaleHorizontalEnabled: function(value) {
          methods.construct.call(this, {
            controllers: {
              scales: {
                horizontal: {
                  enabled: value
                }
              }
            }
          });
        }, // setScaleHorizontalEnabled


        /////////////////////////////////////////////////////////////////////////////
        //! set horizontal scale enabled
        setScaleHorizontalFit: function(value) {
          methods.construct.call(this, {
            controllers: {
              scales: {
                horizontal: {
                  fit: value
                }
              }
            }
          });
        }, // setScaleHorizontalFit


        /////////////////////////////////////////////////////////////////////////////
        //! set horizontal scale quantity
        setScaleHorizontalQuantity: function(value) {
          this.options.controllers.scales.horizontal.quantity = value;
        }, // setScaleHorizontalQuantity


        /////////////////////////////////////////////////////////////////////////////
        //! set horizontal scale min
        setScaleHorizontalMin: function(value) {
          this.options.controllers.scales.horizontal.min = value;
        }, // setScaleHorizontalMin


        /////////////////////////////////////////////////////////////////////////////
        //! set horizontal scale max
        setScaleHorizontalMax: function(value) {
          this.options.controllers.scales.horizontal.max = value;
        }, // setScaleHorizontalMax

        
        /////////////////////////////////////////////////////////////////////////////
        //! set vertical scale enabled
        setScaleVerticalEnabled: function(value) {
          methods.construct.call(this, {
            controllers: {
              scales: {
                vertical: {
                  enabled: value
                }
              }
            }
          });
        }, // setScaleVerticalEnabled


        /////////////////////////////////////////////////////////////////////////////
        //! set vertical scale enabled
        setScaleVerticalFit: function(value) {
          methods.construct.call(this, {
            controllers: {
              scales: {
                vertical: {
                  fit: value
                }
              }
            }
          });
        }, // setScaleVerticalFit


        /////////////////////////////////////////////////////////////////////////////
        //! set vertical scale quantity
        setScaleVerticalQuantity: function(value) {
          this.options.controllers.scales.vertical.quantity = value;
        }, // setScaleVerticalQuantity


        /////////////////////////////////////////////////////////////////////////////
        //! set waterfall pixel width
        setWaterfallPixelWidth: function(value) {
          methods.construct.call(this, {
            controllers: {
              waterfall: {
                pixel: {
                  width: value
                }
              }
            }
          });
        }, // setWaterfallPixelWidth


        /////////////////////////////////////////////////////////////////////////////
        //! set waterfall pixel height
        setWaterfallPixelHeight: function(value) {
          methods.construct.call(this, {
            controllers: {
              waterfall: {
                pixel: {
                  height: value
                }
              }
            }
          });
        }, // setWaterfallPixelHeight


        /////////////////////////////////////////////////////////////////////////////
        //! start plugin
        start: function() {
          var instance = this;

          //! request animation frame function          
          function requestAnimationFrame() {
            // execute control
            methods.execute.call(instance);

            // animate view
            methods.draw.call(instance);

            /*          
            // increment profiler
            if (instance.options.profiler.enabled == true) {
              instance.options.profiler.frames = instance.options.profiler.frames + 1;
            }
            */

            // request next animation frame
            if (instance.options.running == true) {
              window.requestAnimationFrame(requestAnimationFrame);
            }
          }

          // set running flag
          this.options.running = true;

          // request next animation frame
          requestAnimationFrame();
        }, // start


        /////////////////////////////////////////////////////////////////////////////
        //! stop plugin
        stop: function() {
          // clear running flag
          this.options.running = false;
        }, // stop


        /////////////////////////////////////////////////////////////////////////////
        //! clear
        clear: function() {
          // clear datasource
          this.options.datasource.incoming = [];
          this.options.datasource.length = null;
          
          // clear buffer canvas
          this.options.display.buffer.context.clearRect(0, 0, this.options.display.buffer.canvas.width, this.options.display.buffer.canvas.height);
          
          // clear active canvas
          this.options.display.active.context.clearRect(0, 0, this.options.display.active.canvas.width, this.options.display.active.canvas.height);
          
          // reset position
          this.options.controllers.scales.vertical.position = 0;
        }, // clear


        /////////////////////////////////////////////////////////////////////////////
        //! push a new data 
        push: function(data) {
          var delta = this.options.controllers.waterfall.width / data.length;

          if ((this.options.controllers.scales.horizontal.fit == true) && (delta < 1)) {
            var i = 0;
            var ratio = 0;
            var sum = 0;
            var count = 0;
            var _data = [];
            
            for (i = 0; i < data.length; i++) {
              sum = sum + data[i];
              count = count + 1;
              
              // increment ratio
              ratio = ratio + delta;

              if (ratio > 1) {
                // push average into result
                _data.push(sum / count);
                
                // reset sum and counter
                sum = 0;
                count = 0;
                
                // decrement ratio
                ratio = ratio - 1;
              }
            }
            if (sum > 0) {
              _data.push(sum / count);
            }

            // set datasource width
            this.options.datasource.width = this.options.controllers.waterfall.width;

            // set datasource length
            this.options.datasource.length = _data.length;

            // push data into incoming queue
            this.options.datasource.incoming.push(_data);
          } else {
            // set datasource length
            this.options.datasource.length = data.length;

            // push data into incoming queue
            this.options.datasource.incoming.push(data);
          }
        }, // push
      }
      
      
      /////////////////////////////////////////////////////////////////////////////
      // preform an action on plugin
      var result = null;

      if ((action == null) || (typeof action === "object")) {
        result = this.each(
          function() {
            methods.construct.apply(this, Array.prototype.slice.call(args, 0));
          });
      } else if (methods[action] != null) {
        switch (action) {
        case "getWidth" :
        case "getHeight" :
        case "options" : {
          result = methods[action].apply(this[0], Array.prototype.slice.call(args, 1));
          break;
        }
        default : {
          result = this.each(
            function() {
              methods[action].apply(this, Array.prototype.slice.call(args, 1));
            });
          break;
        }
        }
      } else {
        console.log("FATAL ERROR > unknown action (name=\"" + action + "\") on JQuery.sgxWaterfall");
      }

      return (result);
    }
  });
})(jQuery)

/*          
          // create a new profiler
          if (this.options.profiler.enabled == true) {
            $(this).append("<hr><div class=\"profiler\"><div id=\"frames\">0 fps</div</div>");

            window.setInterval(function() {
                $(instance).find("#frames").html((1000 * instance.options.profiler.frames) / (1000 / instance.options.profiler.interval) + " fps"); 
                instance.options.profiler.frames = 0;
              }, 1000 / this.options.profiler.interval);
          }
          */
