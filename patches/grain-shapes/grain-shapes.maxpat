{
 "patcher": {
  "fileversion": 1,
  "appversion": {
   "major": 9,
   "minor": 0,
   "revision": 0,
   "architecture": "x64",
   "modernui": 1
  },
  "classnamespace": "box",
  "rect": [
   100.0,
   100.0,
   1300.0,
   640.0
  ],
  "gridsize": [
   15.0,
   15.0
  ],
  "boxes": [
   {
    "box": {
     "id": "obj-1",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      20.0,
      14.0,
      620.0,
      24.0
     ],
     "text": "Grain shapes \u2014 envelopes computed in gen~ from each grain's phase",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      14.0,
      720.0,
      37.0
     ],
     "fontname": "Monaco",
     "fontsize": 14.0,
     "fontface": 1,
     "textcolor": [
      1.0,
      0.55,
      0.0,
      1.0
     ],
     "presentation_linecount": 2
    }
   },
   {
    "box": {
     "id": "obj-2",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      20.0,
      60.0,
      330.0,
      22.0
     ],
     "text": "loadmess 20. 80. 0.3 0.05 0. 0.5"
    }
   },
   {
    "box": {
     "id": "obj-3",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 7,
     "outlettype": [
      "",
      "",
      "",
      "",
      "",
      "",
      ""
     ],
     "patching_rect": [
      20.0,
      110.0,
      129.0,
      22.0
     ],
     "text": "unjoin 6"
    }
   },
   {
    "box": {
     "id": "obj-4",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      20.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      130.0,
      200.0,
      70.0,
      22.0
     ],
     "minimum": 0.5,
     "maximum": 500.0
    }
   },
   {
    "box": {
     "id": "obj-5",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      96.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "rate",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      202.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-6",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      20.0,
      225.0,
      130.0,
      22.0
     ],
     "text": "prepend rate"
    }
   },
   {
    "box": {
     "id": "obj-7",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      170.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      130.0,
      230.0,
      70.0,
      22.0
     ],
     "minimum": 2.0,
     "maximum": 2000.0
    }
   },
   {
    "box": {
     "id": "obj-8",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      246.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "dur",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      232.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-9",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      170.0,
      225.0,
      120.0,
      22.0
     ],
     "text": "prepend dur"
    }
   },
   {
    "box": {
     "id": "obj-10",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      320.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      130.0,
      260.0,
      70.0,
      22.0
     ],
     "minimum": 0.0,
     "maximum": 1.0
    }
   },
   {
    "box": {
     "id": "obj-11",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      396.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "pos",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      262.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-12",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      320.0,
      225.0,
      120.0,
      22.0
     ],
     "text": "prepend pos"
    }
   },
   {
    "box": {
     "id": "obj-13",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      470.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      380.0,
      200.0,
      70.0,
      22.0
     ],
     "minimum": 0.0,
     "maximum": 1.0
    }
   },
   {
    "box": {
     "id": "obj-14",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      546.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "spray",
     "presentation": 1,
     "presentation_rect": [
      270.0,
      202.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-15",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      470.0,
      225.0,
      140.0,
      22.0
     ],
     "text": "prepend spray"
    }
   },
   {
    "box": {
     "id": "obj-16",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      620.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      380.0,
      230.0,
      70.0,
      22.0
     ],
     "minimum": -24.0,
     "maximum": 24.0
    }
   },
   {
    "box": {
     "id": "obj-17",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      696.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "pitch",
     "presentation": 1,
     "presentation_rect": [
      270.0,
      232.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-18",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      620.0,
      225.0,
      140.0,
      22.0
     ],
     "text": "prepend pitch"
    }
   },
   {
    "box": {
     "id": "obj-19",
     "maxclass": "flonum",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      770.0,
      170.0,
      70.0,
      22.0
     ],
     "presentation": 1,
     "presentation_rect": [
      380.0,
      260.0,
      70.0,
      22.0
     ],
     "minimum": 0.0,
     "maximum": 1.0
    }
   },
   {
    "box": {
     "id": "obj-20",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      846.0,
      170.0,
      60.0,
      18.0
     ],
     "text": "shape",
     "presentation": 1,
     "presentation_rect": [
      270.0,
      262.0,
      105.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-21",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      770.0,
      225.0,
      140.0,
      22.0
     ],
     "text": "prepend shape"
    }
   },
   {
    "box": {
     "id": "obj-22",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      960.0,
      330.0,
      460.0,
      18.0
     ],
     "text": "0 = sharp attack, decay   0.5 = bell   1 = slow swell, sharp end",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      292.0,
      480.0,
      37.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ],
     "presentation_linecount": 2
    }
   },
   {
    "box": {
     "id": "obj-23",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 3,
     "outlettype": [
      "signal",
      "signal",
      "signal"
     ],
     "patching_rect": [
      20.0,
      320.0,
      300.0,
      22.0
     ],
     "text": "gen~",
     "patcher": {
      "fileversion": 1,
      "appversion": {
       "major": 9,
       "minor": 0,
       "revision": 0,
       "architecture": "x64",
       "modernui": 1
      },
      "classnamespace": "dsp.gen",
      "rect": [
       100.0,
       100.0,
       760.0,
       900.0
      ],
      "gridsize": [
       15.0,
       15.0
      ],
      "boxes": [
       {
        "box": {
         "id": "obj-1",
         "maxclass": "codebox",
         "code": "// Grain cloud: up to 32 grains at once.\n// Each grain's envelope is computed from its own phase (0..1),\n// so the shape can morph smoothly while grains play.\n\n// shape 0 = sharp attack, exponential decay\n// shape 0.5 = Hann bell\n// shape 1 = reverse: slow swell, sharp end\ngrainenv(ph, sh) {\n\thann = 0.5 - 0.5 * cos(twopi * ph);\n\tdec = exp(-6 * ph) * min(ph * 50, 1);\n\trdec = exp(-6 * (1 - ph)) * min((1 - ph) * 50, 1);\n\tlo = mix(dec, hann, clamp(sh * 2, 0, 1));\n\thi = mix(hann, rdec, clamp(sh * 2 - 1, 0, 1));\n\treturn sh < 0.5 ? lo : hi;\n}\n\nBuffer src(\"GRAINSRC\");\nData voices(32, 5);   // per grain: 0 phase, 1 phase step, 2 start (samples), 3 span (samples), 4 pan\nParam rate(20);       // grains per second\nParam dur(80);        // grain length in ms\nParam pos(0.3);       // read position in the sound, 0..1\nParam spray(0.05);    // random spread around pos\nParam pitch(0);       // semitones\nParam shape(0.5);     // envelope shape, 0..1\nHistory count(0), wait(0), preview(0);\n\nlen = dim(src);\nsh = clamp(shape, 0, 1);\ndurs = mstosamps(clamp(dur, 2, 2000));\n\n// Scheduler: start a new grain when the wait runs out. The wait jitters a little.\ncount += 1;\nif (count >= wait) {\n\tcount = 0;\n\twait = samplerate / clamp(rate, 0.5, 500) * (1 + 0.3 * noise());\n\tfound = -1;\n\tfor (i = 0; i < 32; i += 1) {\n\t\tstep = peek(voices, i, 1);\n\t\tif (found < 0 && step <= 0) {\n\t\t\tfound = i;\n\t\t}\n\t}\n\tif (found >= 0) {\n\t\tstart = clamp(pos + spray * noise(), 0, 1) * len;\n\t\tpoke(voices, 0, found, 0);\n\t\tpoke(voices, 1 / durs, found, 1);\n\t\tpoke(voices, start, found, 2);\n\t\tpoke(voices, durs * pow(2, pitch / 12), found, 3);\n\t\tpoke(voices, 0.5 + 0.4 * noise(), found, 4);\n\t}\n}\n\n// Play every active grain.\noutL = 0;\noutR = 0;\nfor (i = 0; i < 32; i += 1) {\n\tstep = peek(voices, i, 1);\n\tif (step > 0) {\n\t\tph = peek(voices, i, 0);\n\t\tidx = peek(voices, i, 2) + ph * peek(voices, i, 3);\n\t\ts = peek(src, idx, interp=\"linear\", boundmode=\"wrap\") * grainenv(ph, sh);\n\t\tpan = peek(voices, i, 4);\n\t\toutL += s * sqrt(1 - pan);\n\t\toutR += s * sqrt(pan);\n\t\tph += step;\n\t\tif (ph >= 1) {\n\t\t\tstep = 0;\n\t\t}\n\t\tpoke(voices, ph, i, 0);\n\t\tpoke(voices, step, i, 1);\n\t}\n}\n\n// Keep the level steady as grains overlap more or less.\ngain = 1 / sqrt(max(rate * dur * 0.001, 1));\nout1 = outL * gain;\nout2 = outR * gain;\n\n// A single repeating grain envelope, for the shape display.\npreview = wrap(preview + 1 / durs, 0, 1);\nout3 = grainenv(preview, sh);\n",
         "fontface": 0,
         "fontname": "<Monospaced>",
         "fontsize": 12.0,
         "numinlets": 0,
         "numoutlets": 3,
         "outlettype": [
          "",
          "",
          ""
         ],
         "patching_rect": [
          20.0,
          20.0,
          700.0,
          780.0
         ]
        }
       },
       {
        "box": {
         "id": "obj-2",
         "maxclass": "newobj",
         "text": "out 1 @comment left",
         "numinlets": 1,
         "numoutlets": 0,
         "patching_rect": [
          20.0,
          830.0,
          120.0,
          22.0
         ]
        }
       },
       {
        "box": {
         "id": "obj-3",
         "maxclass": "newobj",
         "text": "out 2 @comment right",
         "numinlets": 1,
         "numoutlets": 0,
         "patching_rect": [
          250.0,
          830.0,
          125.0,
          22.0
         ]
        }
       },
       {
        "box": {
         "id": "obj-4",
         "maxclass": "newobj",
         "text": "out 3 @comment shape preview",
         "numinlets": 1,
         "numoutlets": 0,
         "patching_rect": [
          480.0,
          830.0,
          175.0,
          22.0
         ]
        }
       }
      ],
      "lines": [
       {
        "patchline": {
         "source": [
          "obj-1",
          0
         ],
         "destination": [
          "obj-2",
          0
         ]
        }
       },
       {
        "patchline": {
         "source": [
          "obj-1",
          1
         ],
         "destination": [
          "obj-3",
          0
         ]
        }
       },
       {
        "patchline": {
         "source": [
          "obj-1",
          2
         ],
         "destination": [
          "obj-4",
          0
         ]
        }
       }
      ]
     }
    }
   },
   {
    "box": {
     "id": "obj-24",
     "maxclass": "live.gain~",
     "numinlets": 2,
     "numoutlets": 5,
     "outlettype": [
      "signal",
      "signal",
      "",
      "float",
      "list"
     ],
     "patching_rect": [
      20.0,
      380.0,
      48.0,
      136.0
     ],
     "presentation": 1,
     "presentation_rect": [
      20.0,
      330.0,
      40.0,
      120.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-25",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      70.0,
      382.0,
      60.0,
      18.0
     ],
     "text": "level",
     "presentation": 1,
     "presentation_rect": [
      66.0,
      330.0,
      60.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-26",
     "maxclass": "ezdac~",
     "numinlets": 2,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      20.0,
      540.0,
      45.0,
      45.0
     ],
     "presentation": 1,
     "presentation_rect": [
      80.0,
      400.0,
      45.0,
      45.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-27",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      75.0,
      552.0,
      180.0,
      18.0
     ],
     "text": "click to start audio",
     "presentation": 1,
     "presentation_rect": [
      130.0,
      414.0,
      150.0,
      37.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ],
     "presentation_linecount": 2
    }
   },
   {
    "box": {
     "id": "obj-28",
     "maxclass": "live.scope~",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      "bang"
     ],
     "patching_rect": [
      260.0,
      380.0,
      184.0,
      68.0
     ],
     "presentation": 1,
     "presentation_rect": [
      500.0,
      200.0,
      240.0,
      160.0
     ],
     "mode": 0,
     "samples": 800.0,
     "trigger_threshold": 0.0,
     "trigger_direction": 1,
     "grid": 3,
     "vertical_divisions": 4,
     "horizontal_divisions": 8,
     "rounded": 3.0,
     "bgcolor": [
      0.1,
      0.11,
      0.13,
      1.0
     ],
     "activebgcolor": [
      0.1,
      0.11,
      0.13,
      1.0
     ],
     "linecolor": [
      1.0,
      0.55,
      0.0,
      1.0
     ],
     "activelinecolor": [
      1.0,
      0.55,
      0.0,
      1.0
     ],
     "gridcolor": [
      0.28,
      0.29,
      0.32,
      1.0
     ],
     "activegridcolor": [
      0.28,
      0.29,
      0.32,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-29",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      470.0,
      382.0,
      140.0,
      18.0
     ],
     "text": "grain shape now",
     "presentation": 1,
     "presentation_rect": [
      500.0,
      180.0,
      240.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-30",
     "maxclass": "message",
     "numinlets": 2,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      960.0,
      60.0,
      80.0,
      22.0
     ],
     "text": "replace",
     "presentation": 1,
     "presentation_rect": [
      20.0,
      146.0,
      60.0,
      37.0
     ],
     "presentation_linecount": 2
    }
   },
   {
    "box": {
     "id": "obj-31",
     "maxclass": "comment",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      1040.0,
      60.0,
      160.0,
      18.0
     ],
     "text": "load your own sound",
     "presentation": 1,
     "presentation_rect": [
      86.0,
      148.0,
      200.0,
      20.0
     ],
     "fontname": "Monaco",
     "fontsize": 10.0,
     "textcolor": [
      0.9,
      0.9,
      0.92,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-32",
     "maxclass": "newobj",
     "numinlets": 1,
     "numoutlets": 2,
     "outlettype": [
      "float",
      "bang"
     ],
     "patching_rect": [
      960.0,
      110.0,
      280.0,
      22.0
     ],
     "text": "buffer~ GRAINSRC jongly.aif"
    }
   },
   {
    "box": {
     "id": "obj-33",
     "maxclass": "waveform~",
     "numinlets": 5,
     "numoutlets": 6,
     "outlettype": [
      "float",
      "float",
      "float",
      "float",
      "list",
      ""
     ],
     "patching_rect": [
      960.0,
      160.0,
      300.0,
      80.0
     ],
     "presentation": 1,
     "presentation_rect": [
      20.0,
      50.0,
      720.0,
      90.0
     ],
     "buffername": "GRAINSRC"
    }
   },
   {
    "box": {
     "id": "obj-34",
     "maxclass": "panel",
     "numinlets": 1,
     "numoutlets": 0,
     "outlettype": [],
     "patching_rect": [
      960.0,
      560.0,
      120.0,
      28.0
     ],
     "presentation": 1,
     "presentation_rect": [
      8.0,
      6.0,
      744.0,
      456.0
     ],
     "background": 1,
     "rounded": 8,
     "bgcolor": [
      0.15,
      0.16,
      0.19,
      1.0
     ]
    }
   },
   {
    "box": {
     "id": "obj-spec-embed",
     "maxclass": "text.codebox",
     "numinlets": 1,
     "numoutlets": 1,
     "outlettype": [
      ""
     ],
     "patching_rect": [
      50.0,
      628.0,
      500.0,
      300.0
     ],
     "code": "--- CLAUDE2MAX SPEC ---\n{\n  \"width\": 1300,\n  \"height\": 640,\n  \"bglocked\": 1,\n  \"openinpresentation\": 1,\n  \"objects\": {\n    \"title\": {\n      \"type\": \"comment\",\n      \"text\": \"Grain shapes \\u2014 envelopes computed in gen~ from each grain's phase\",\n      \"pos\": [\n        20,\n        14\n      ],\n      \"size\": [\n        620,\n        24\n      ],\n      \"presentation\": [\n        20,\n        14,\n        720,\n        37.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 14.0,\n        \"fontface\": 1,\n        \"textcolor\": [\n          1.0,\n          0.55,\n          0.0,\n          1.0\n        ]\n      }\n    },\n    \"init\": {\n      \"type\": \"newobj\",\n      \"text\": \"loadmess 20. 80. 0.3 0.05 0. 0.5\",\n      \"pos\": [\n        20,\n        60\n      ]\n    },\n    \"split\": {\n      \"type\": \"newobj\",\n      \"text\": \"unjoin 6\",\n      \"pos\": [\n        20,\n        110\n      ]\n    },\n    \"rate\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        20,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": 0.5,\n        \"maximum\": 500.0\n      },\n      \"presentation\": [\n        130,\n        200,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"rate_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"rate\",\n      \"pos\": [\n        96,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        20,\n        202,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"rate_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend rate\",\n      \"pos\": [\n        20,\n        225\n      ]\n    },\n    \"dur\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        170,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": 2.0,\n        \"maximum\": 2000.0\n      },\n      \"presentation\": [\n        130,\n        230,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"dur_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"dur\",\n      \"pos\": [\n        246,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        20,\n        232,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"dur_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend dur\",\n      \"pos\": [\n        170,\n        225\n      ]\n    },\n    \"pos\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        320,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": 0.0,\n        \"maximum\": 1.0\n      },\n      \"presentation\": [\n        130,\n        260,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"pos_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"pos\",\n      \"pos\": [\n        396,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        20,\n        262,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"pos_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend pos\",\n      \"pos\": [\n        320,\n        225\n      ]\n    },\n    \"spray\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        470,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": 0.0,\n        \"maximum\": 1.0\n      },\n      \"presentation\": [\n        380,\n        200,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"spray_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"spray\",\n      \"pos\": [\n        546,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        270,\n        202,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"spray_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend spray\",\n      \"pos\": [\n        470,\n        225\n      ]\n    },\n    \"pitch\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        620,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": -24.0,\n        \"maximum\": 24.0\n      },\n      \"presentation\": [\n        380,\n        230,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"pitch_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"pitch\",\n      \"pos\": [\n        696,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        270,\n        232,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"pitch_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend pitch\",\n      \"pos\": [\n        620,\n        225\n      ]\n    },\n    \"shape\": {\n      \"type\": \"flonum\",\n      \"pos\": [\n        770,\n        170\n      ],\n      \"attrs\": {\n        \"minimum\": 0.0,\n        \"maximum\": 1.0\n      },\n      \"presentation\": [\n        380,\n        260,\n        70,\n        22\n      ],\n      \"size\": [\n        70,\n        22\n      ]\n    },\n    \"shape_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"shape\",\n      \"pos\": [\n        846,\n        170\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        270,\n        262,\n        105,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"shape_pre\": {\n      \"type\": \"newobj\",\n      \"text\": \"prepend shape\",\n      \"pos\": [\n        770,\n        225\n      ]\n    },\n    \"shape_hint\": {\n      \"type\": \"comment\",\n      \"text\": \"0 = sharp attack, decay   0.5 = bell   1 = slow swell, sharp end\",\n      \"pos\": [\n        960,\n        330\n      ],\n      \"size\": [\n        460,\n        18\n      ],\n      \"presentation\": [\n        20,\n        292,\n        480,\n        37.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"gen\": {\n      \"type\": \"newobj\",\n      \"text\": \"gen~\",\n      \"pos\": [\n        20,\n        320\n      ],\n      \"size\": [\n        300,\n        22\n      ],\n      \"inlets\": 1,\n      \"outlets\": 3,\n      \"outlettype\": [\n        \"signal\",\n        \"signal\",\n        \"signal\"\n      ],\n      \"maxpat\": {\n        \"fileversion\": 1,\n        \"appversion\": {\n          \"major\": 9,\n          \"minor\": 0,\n          \"revision\": 0,\n          \"architecture\": \"x64\",\n          \"modernui\": 1\n        },\n        \"classnamespace\": \"dsp.gen\",\n        \"rect\": [\n          100.0,\n          100.0,\n          760.0,\n          900.0\n        ],\n        \"gridsize\": [\n          15.0,\n          15.0\n        ],\n        \"boxes\": [\n          {\n            \"box\": {\n              \"id\": \"obj-1\",\n              \"maxclass\": \"codebox\",\n              \"code\": \"// Grain cloud: up to 32 grains at once.\\n// Each grain's envelope is computed from its own phase (0..1),\\n// so the shape can morph smoothly while grains play.\\n\\n// shape 0 = sharp attack, exponential decay\\n// shape 0.5 = Hann bell\\n// shape 1 = reverse: slow swell, sharp end\\ngrainenv(ph, sh) {\\n\\thann = 0.5 - 0.5 * cos(twopi * ph);\\n\\tdec = exp(-6 * ph) * min(ph * 50, 1);\\n\\trdec = exp(-6 * (1 - ph)) * min((1 - ph) * 50, 1);\\n\\tlo = mix(dec, hann, clamp(sh * 2, 0, 1));\\n\\thi = mix(hann, rdec, clamp(sh * 2 - 1, 0, 1));\\n\\treturn sh < 0.5 ? lo : hi;\\n}\\n\\nBuffer src(\\\"GRAINSRC\\\");\\nData voices(32, 5);   // per grain: 0 phase, 1 phase step, 2 start (samples), 3 span (samples), 4 pan\\nParam rate(20);       // grains per second\\nParam dur(80);        // grain length in ms\\nParam pos(0.3);       // read position in the sound, 0..1\\nParam spray(0.05);    // random spread around pos\\nParam pitch(0);       // semitones\\nParam shape(0.5);     // envelope shape, 0..1\\nHistory count(0), wait(0), preview(0);\\n\\nlen = dim(src);\\nsh = clamp(shape, 0, 1);\\ndurs = mstosamps(clamp(dur, 2, 2000));\\n\\n// Scheduler: start a new grain when the wait runs out. The wait jitters a little.\\ncount += 1;\\nif (count >= wait) {\\n\\tcount = 0;\\n\\twait = samplerate / clamp(rate, 0.5, 500) * (1 + 0.3 * noise());\\n\\tfound = -1;\\n\\tfor (i = 0; i < 32; i += 1) {\\n\\t\\tstep = peek(voices, i, 1);\\n\\t\\tif (found < 0 && step <= 0) {\\n\\t\\t\\tfound = i;\\n\\t\\t}\\n\\t}\\n\\tif (found >= 0) {\\n\\t\\tstart = clamp(pos + spray * noise(), 0, 1) * len;\\n\\t\\tpoke(voices, 0, found, 0);\\n\\t\\tpoke(voices, 1 / durs, found, 1);\\n\\t\\tpoke(voices, start, found, 2);\\n\\t\\tpoke(voices, durs * pow(2, pitch / 12), found, 3);\\n\\t\\tpoke(voices, 0.5 + 0.4 * noise(), found, 4);\\n\\t}\\n}\\n\\n// Play every active grain.\\noutL = 0;\\noutR = 0;\\nfor (i = 0; i < 32; i += 1) {\\n\\tstep = peek(voices, i, 1);\\n\\tif (step > 0) {\\n\\t\\tph = peek(voices, i, 0);\\n\\t\\tidx = peek(voices, i, 2) + ph * peek(voices, i, 3);\\n\\t\\ts = peek(src, idx, interp=\\\"linear\\\", boundmode=\\\"wrap\\\") * grainenv(ph, sh);\\n\\t\\tpan = peek(voices, i, 4);\\n\\t\\toutL += s * sqrt(1 - pan);\\n\\t\\toutR += s * sqrt(pan);\\n\\t\\tph += step;\\n\\t\\tif (ph >= 1) {\\n\\t\\t\\tstep = 0;\\n\\t\\t}\\n\\t\\tpoke(voices, ph, i, 0);\\n\\t\\tpoke(voices, step, i, 1);\\n\\t}\\n}\\n\\n// Keep the level steady as grains overlap more or less.\\ngain = 1 / sqrt(max(rate * dur * 0.001, 1));\\nout1 = outL * gain;\\nout2 = outR * gain;\\n\\n// A single repeating grain envelope, for the shape display.\\npreview = wrap(preview + 1 / durs, 0, 1);\\nout3 = grainenv(preview, sh);\\n\",\n              \"fontface\": 0,\n              \"fontname\": \"<Monospaced>\",\n              \"fontsize\": 12.0,\n              \"numinlets\": 0,\n              \"numoutlets\": 3,\n              \"outlettype\": [\n                \"\",\n                \"\",\n                \"\"\n              ],\n              \"patching_rect\": [\n                20.0,\n                20.0,\n                700.0,\n                780.0\n              ]\n            }\n          },\n          {\n            \"box\": {\n              \"id\": \"obj-2\",\n              \"maxclass\": \"newobj\",\n              \"text\": \"out 1 @comment left\",\n              \"numinlets\": 1,\n              \"numoutlets\": 0,\n              \"patching_rect\": [\n                20.0,\n                830.0,\n                120.0,\n                22.0\n              ]\n            }\n          },\n          {\n            \"box\": {\n              \"id\": \"obj-3\",\n              \"maxclass\": \"newobj\",\n              \"text\": \"out 2 @comment right\",\n              \"numinlets\": 1,\n              \"numoutlets\": 0,\n              \"patching_rect\": [\n                250.0,\n                830.0,\n                125.0,\n                22.0\n              ]\n            }\n          },\n          {\n            \"box\": {\n              \"id\": \"obj-4\",\n              \"maxclass\": \"newobj\",\n              \"text\": \"out 3 @comment shape preview\",\n              \"numinlets\": 1,\n              \"numoutlets\": 0,\n              \"patching_rect\": [\n                480.0,\n                830.0,\n                175.0,\n                22.0\n              ]\n            }\n          }\n        ],\n        \"lines\": [\n          {\n            \"patchline\": {\n              \"source\": [\n                \"obj-1\",\n                0\n              ],\n              \"destination\": [\n                \"obj-2\",\n                0\n              ]\n            }\n          },\n          {\n            \"patchline\": {\n              \"source\": [\n                \"obj-1\",\n                1\n              ],\n              \"destination\": [\n                \"obj-3\",\n                0\n              ]\n            }\n          },\n          {\n            \"patchline\": {\n              \"source\": [\n                \"obj-1\",\n                2\n              ],\n              \"destination\": [\n                \"obj-4\",\n                0\n              ]\n            }\n          }\n        ]\n      }\n    },\n    \"gain\": {\n      \"type\": \"live.gain~\",\n      \"pos\": [\n        20,\n        380\n      ],\n      \"presentation\": [\n        20,\n        330,\n        40,\n        120\n      ]\n    },\n    \"gain_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"level\",\n      \"pos\": [\n        70,\n        382\n      ],\n      \"size\": [\n        60,\n        18\n      ],\n      \"presentation\": [\n        66,\n        330,\n        60,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"dac\": {\n      \"type\": \"ezdac~\",\n      \"pos\": [\n        20,\n        540\n      ],\n      \"presentation\": [\n        80,\n        400,\n        45,\n        45\n      ]\n    },\n    \"dac_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"click to start audio\",\n      \"pos\": [\n        75,\n        552\n      ],\n      \"size\": [\n        180,\n        18\n      ],\n      \"presentation\": [\n        130,\n        414,\n        150,\n        37.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"scope\": {\n      \"type\": \"live.scope~\",\n      \"pos\": [\n        260,\n        380\n      ],\n      \"presentation\": [\n        500,\n        200,\n        240,\n        160\n      ],\n      \"attrs\": {\n        \"mode\": 0,\n        \"samples\": 800.0,\n        \"trigger_threshold\": 0.0,\n        \"trigger_direction\": 1,\n        \"grid\": 3,\n        \"vertical_divisions\": 4,\n        \"horizontal_divisions\": 8,\n        \"rounded\": 3.0,\n        \"bgcolor\": [\n          0.1,\n          0.11,\n          0.13,\n          1.0\n        ],\n        \"activebgcolor\": [\n          0.1,\n          0.11,\n          0.13,\n          1.0\n        ],\n        \"linecolor\": [\n          1.0,\n          0.55,\n          0.0,\n          1.0\n        ],\n        \"activelinecolor\": [\n          1.0,\n          0.55,\n          0.0,\n          1.0\n        ],\n        \"gridcolor\": [\n          0.28,\n          0.29,\n          0.32,\n          1.0\n        ],\n        \"activegridcolor\": [\n          0.28,\n          0.29,\n          0.32,\n          1.0\n        ]\n      }\n    },\n    \"scope_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"grain shape now\",\n      \"pos\": [\n        470,\n        382\n      ],\n      \"size\": [\n        140,\n        18\n      ],\n      \"presentation\": [\n        500,\n        180,\n        240,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"replace\": {\n      \"type\": \"message\",\n      \"text\": \"replace\",\n      \"pos\": [\n        960,\n        60\n      ],\n      \"presentation\": [\n        20,\n        146,\n        60,\n        37.0\n      ]\n    },\n    \"replace_lbl\": {\n      \"type\": \"comment\",\n      \"text\": \"load your own sound\",\n      \"pos\": [\n        1040,\n        60\n      ],\n      \"size\": [\n        160,\n        18\n      ],\n      \"presentation\": [\n        86,\n        148,\n        200,\n        20.0\n      ],\n      \"attrs\": {\n        \"fontname\": \"Monaco\",\n        \"fontsize\": 10.0,\n        \"textcolor\": [\n          0.9,\n          0.9,\n          0.92,\n          1.0\n        ]\n      }\n    },\n    \"buf\": {\n      \"type\": \"newobj\",\n      \"text\": \"buffer~ GRAINSRC jongly.aif\",\n      \"pos\": [\n        960,\n        110\n      ]\n    },\n    \"wave\": {\n      \"type\": \"waveform~\",\n      \"pos\": [\n        960,\n        160\n      ],\n      \"size\": [\n        300,\n        80\n      ],\n      \"attrs\": {\n        \"buffername\": \"GRAINSRC\"\n      },\n      \"presentation\": [\n        20,\n        50,\n        720,\n        90\n      ]\n    },\n    \"panel\": {\n      \"type\": \"panel\",\n      \"pos\": [\n        960,\n        560\n      ],\n      \"size\": [\n        120,\n        28\n      ],\n      \"presentation\": [\n        8,\n        6,\n        744,\n        456\n      ],\n      \"attrs\": {\n        \"background\": 1,\n        \"rounded\": 8,\n        \"bgcolor\": [\n          0.15,\n          0.16,\n          0.19,\n          1.0\n        ]\n      }\n    }\n  },\n  \"connections\": [\n    [\n      \"init\",\n      0,\n      \"split\",\n      0\n    ],\n    [\n      \"split\",\n      0,\n      \"rate\",\n      0\n    ],\n    [\n      \"rate\",\n      0,\n      \"rate_pre\",\n      0\n    ],\n    [\n      \"rate_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"split\",\n      1,\n      \"dur\",\n      0\n    ],\n    [\n      \"dur\",\n      0,\n      \"dur_pre\",\n      0\n    ],\n    [\n      \"dur_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"split\",\n      2,\n      \"pos\",\n      0\n    ],\n    [\n      \"pos\",\n      0,\n      \"pos_pre\",\n      0\n    ],\n    [\n      \"pos_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"split\",\n      3,\n      \"spray\",\n      0\n    ],\n    [\n      \"spray\",\n      0,\n      \"spray_pre\",\n      0\n    ],\n    [\n      \"spray_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"split\",\n      4,\n      \"pitch\",\n      0\n    ],\n    [\n      \"pitch\",\n      0,\n      \"pitch_pre\",\n      0\n    ],\n    [\n      \"pitch_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"split\",\n      5,\n      \"shape\",\n      0\n    ],\n    [\n      \"shape\",\n      0,\n      \"shape_pre\",\n      0\n    ],\n    [\n      \"shape_pre\",\n      0,\n      \"gen\",\n      0\n    ],\n    [\n      \"gen\",\n      0,\n      \"gain\",\n      0\n    ],\n    [\n      \"gen\",\n      1,\n      \"gain\",\n      1\n    ],\n    [\n      \"gain\",\n      0,\n      \"dac\",\n      0\n    ],\n    [\n      \"gain\",\n      1,\n      \"dac\",\n      1\n    ],\n    [\n      \"gen\",\n      2,\n      \"scope\",\n      0\n    ],\n    [\n      \"replace\",\n      0,\n      \"buf\",\n      0\n    ]\n  ]\n}\n--- END SPEC ---",
     "fontsize": 9.0,
     "hidden": 1
    }
   }
  ],
  "lines": [
   {
    "patchline": {
     "destination": [
      "obj-3",
      0
     ],
     "source": [
      "obj-2",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-4",
      0
     ],
     "source": [
      "obj-3",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-6",
      0
     ],
     "source": [
      "obj-4",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-6",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-7",
      0
     ],
     "source": [
      "obj-3",
      1
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-9",
      0
     ],
     "source": [
      "obj-7",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-9",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-10",
      0
     ],
     "source": [
      "obj-3",
      2
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-12",
      0
     ],
     "source": [
      "obj-10",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-12",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-13",
      0
     ],
     "source": [
      "obj-3",
      3
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-15",
      0
     ],
     "source": [
      "obj-13",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-15",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-16",
      0
     ],
     "source": [
      "obj-3",
      4
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-18",
      0
     ],
     "source": [
      "obj-16",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-18",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-19",
      0
     ],
     "source": [
      "obj-3",
      5
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-21",
      0
     ],
     "source": [
      "obj-19",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-23",
      0
     ],
     "source": [
      "obj-21",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-24",
      0
     ],
     "source": [
      "obj-23",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-24",
      1
     ],
     "source": [
      "obj-23",
      1
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-26",
      0
     ],
     "source": [
      "obj-24",
      0
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-26",
      1
     ],
     "source": [
      "obj-24",
      1
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-28",
      0
     ],
     "source": [
      "obj-23",
      2
     ]
    }
   },
   {
    "patchline": {
     "destination": [
      "obj-32",
      0
     ],
     "source": [
      "obj-30",
      0
     ]
    }
   }
  ],
  "default_fontsize": 12.0,
  "default_fontname": "Arial",
  "openinpresentation": 1,
  "bglocked": 1
 }
}