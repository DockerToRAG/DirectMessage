on run argv
	set docName to item 1 of argv
	set sepRec to (ASCII character 30)
	set sepField to (ASCII character 31)
	set out to ""
	with timeout of 300 seconds
		tell application "Microsoft Word"
			set d to document docName
			try
				set out to out & "VIEW" & sepField & (show hidden text of view of active window of d) & sepField & (show all of view of active window of d) & sepRec
			end try
			set n to count of paragraphs of d
			repeat with i from 1 to n
				set r to text object of paragraph i of d
				set t to content of r
				if (length of t) > 28 then set t to text 1 thru 28 of t
				set ls to ""
				set lv to ""
				try
					set lf to list format of r
					set ls to list string of lf
					set lv to (list level number of lf) as text
				end try
				set out to out & "P" & sepField & i & sepField & ls & sepField & lv & sepField & t & sepRec
			end repeat
			set ns to count of shapes of d
			repeat with j from 1 to ns
				try
					set tf to text frame of shape j of d
					if has text of tf then
						set tr to text range of tf
						set m to count of paragraphs of tr
						repeat with k from 1 to m
							set r to text object of paragraph k of tr
							set t to content of r
							if (length of t) > 28 then set t to text 1 thru 28 of t
							set ls to ""
							set lv to ""
							try
								set lf to list format of r
								set ls to list string of lf
								set lv to (list level number of lf) as text
							end try
							set out to out & "S" & sepField & j & "." & k & sepField & ls & sepField & lv & sepField & t & sepRec
						end repeat
					end if
				end try
			end repeat
		end tell
	end timeout
	return out
end run
