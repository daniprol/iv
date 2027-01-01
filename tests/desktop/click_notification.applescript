-- Does something with the notification that shows a text. For example, `make press` clicks on the one with the title "make".
-- Fails if there is none.
on run arguments
	set {shown, wanted} to arguments
	tell application "System Events"
		tell (first process whose bundle identifier is "com.apple.notificationcenterui")
			set elements to entire contents of window 1
			set notification to missing value
			repeat with i from 1 to count of elements
				set element to item i of elements
				set part_kind to ""
				set part_text to ""
				try
					set part_kind to subrole of element as text
				end try
				try
					set part_text to value of element as text
				end try
				-- Its texts come after the notification itself.
				if part_kind starts with "AXNotificationCenter" then set notification to element
				if part_text is shown then
					set names to description of every action of notification
					repeat with j from 1 to count of names
						if item j of names is wanted then
							perform action j of notification
							return
						end if
					end repeat
				end if
			end repeat
		end tell
	end tell
	error "There is no notification for this."
end run
