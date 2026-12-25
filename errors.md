# FATAL (0-100)

0 - Failed to properly initialize prompt.
    This means that the script failed to read the 'prompt' file for the generation instructions. The app requires the prompt for proper generation for parsing and will quit. The file may not exist or may be empty.

1 - Failed to initialize Vosk speech recognition.
    This means that the script failed to start up the speech recognition for Vosk. The app requires Vosk for detecting speech and will quit. The Vosk model may not have loaded properly or the Vosk model may not be installed.

2 - Failed to initialize KiloBuddy.
    This means that the script experienced an error while initializing necessary assets for the app. The app will quit.

# ERRORS (101-300)

101 - Invalid update type in file.
    This means that the script read a string from 'updates' that was not 'release' or 'pre-release'. The app will fallback to the type 'release' and will not fail. The file contains a string that is incorrectly formatted.

102 - Updates file not found.
    This means that the 'updates' file does not exist. The app will fallback to the type 'release' and will not fail.

103 - Failed to load update type.
    This means that the script had an unknown error while reading the 'updates' file. The app will fallback to the type 'release' and will not fail.

104 - Version not found.
    This means that the script read a string from 'version' that was 'empty', 'null', or 'none'. The app will fallback to the version 'v0.0' and will not fail. The file contains a string that is incorrectly formatted.

105 - Version file not found.
    This means that the 'version' file does not exist. The app will fallback to the version 'v0.0' and will not fail.

106 - Failed to load version.
    This means that the script had an unknown error while reading the 'version' file. The app will fallback to the version 'v0.0' and will not fail.

107 - OS version file not found.
    This means that the 'os_version' file does not exist. The app will fallback to auto-detecting the operating system and will not fail.

108 - Failed to load OS version.
    This means that the script had an unknown error while reading the 'os_version' file. The app will fallback to auto-detecting the operating system and will not fail.

109 - Invalid wake word.
    This means that the script read a string from 'settings' that was not a valid wake word. The app will fallback to the wake word 'computer' and will not fail.

110 - Invalid manage_ollama value.
    This means that the script read a string from 'settings' that was not a valid boolean value for manage_ollama. The app will fallback to the default 'false' and will not fail.

111 - Failed to parse wake word.
    This means that the script had an unknown error while reading the wake word from 'settings'. The app will fallback to the wake word 'computer' and will not fail.

112 - Invalid AI preference.
    This means that the script read a string from 'settings' that was not a valid preference. The app will fallback to the order 'gemini, chatgpt, claude' and will not fail.

113 - Failed to parse manage_ollama setting.
    This means that the script had an unknown error while reading the manage_ollama setting from 'settings'. The app will fallback to the default 'false' and will not fail.

114 - Failed to parse AI preference.
    This means that the script had an unknown error while reading the preference from 'settings'. The app will fallback to the order 'gemini, chatgpt, claude' and will not fail.

115 - Invalid Gemini API key format.
    This means that the script read a string from 'settings' that was not a valid API key for Gemini. The app will not fail, but will be unable to use Gemini.

116 - Failed to parse Gemini API key.
    This means that the script had an unknown error reading the Gemini API key from 'settings'. The app will not fail, but will be unable to use Gemini.

117 - Failed to stop audio stream.
    This means that the script had an unknown error while trying to stop the audio stream used for voice recognition.

118 - Invalid ChatGPT API key format.
    This means that the script read a string from 'settings' that was not a valid API key for ChatGPT. The app will not fail, but will be unable to use ChatGPT.

119 - Failed to parse ChatGPT API key.
    This means that the script had an unknown error reading the ChatGPT API key from 'settings'. The app will not fail, but will be unable to use ChatGPT.

120 - Failed to save settings.
    This means that the script had an unknown error while trying to save the 'settings' file. The app will not fail, but the settings may not be saved.

121 - Invalid Claude API key format.
    This means that the script read a string from 'settings' that was not a valid API key for Claude. The app will not fail, but will be unable to use Claude.

122 - Failed to parse Cluade API key.
    This means that the script had an unknown error reading the Claude API key from 'settings'. The app will not fail, but will be unable to use ChatGPT.

123 - Invalid truncation length value.
    This means that the script read a value from 'settings' for the truncation length that was not a valid integer greater than 0. The app will not fail, but will use the default truncation length.

124 - Prompt file is empty.
    This means that the script found the prompt length to be zero. The app requires the prompt file for proper generation parsing and will fail.

125 - Prompt file not found.
    This means that the file 'prompt' does not exist. The app requires the prompt file for proper generation parsing and will fail.

126 - Failed to load prompt.
    This means that the script had an unknown error while reading the 'prompt' file. The app requires the prompt file for proper generation parsing and will fail.

127 - Unrecognized AI model preference.
    This means that the script has a model preference saved to the AI_PREFERENCE variable that was not correctly parsed. The generation will fail but the app will keep running.

128 - Failed to generate text with ChatGPT.
    This means that the script had an unknown error while trying to use ChatGPT to generate text. The generation will fail, but the app will keep running. The ChatGPT API key may be invalid.

129 - ChatGPT API Timeout.
    This means that the ChatGPT API did not respond before the maximum time allowed for generation was reached. The generation will fail, but the app will keep running.

130 - Failed to generate text with Claude.
    This means that the script had an unknown error while trying to use Claude to generate text. The generation will fail, but the app will keep running. The Claude API key may be invalid.

131 - Claude API Timeout.
    This means that the Claude API did not respond before the maximum time allowed for generation was reached. The generation will fail, but the app will keep running.

132 - Failed to generate text with Gemini.
    This means that the script had an unknown error while trying to use Gemini to generate text. The generation will fail, but the app will keep running. The Gemini API key may be invalid.

133 - Gemini API Timeout.
    This means that the Gemini API did not respond before the maximum time allowed for generation was reached. The generation will fail, but the app will keep running.

134 - Failed to listen for wake word.
    This means that Vosk failed to start up properly. The app will try to restart Vosk every 0.25 seconds and will not fail.

135 - Failed to listen for command.
    This means that Vosk failed to start up properly. The listening will stop, but the app will keep running.

136 - No response generated.
    This means that the script received no response from generation. Command processing will fail, but the app will keep running.

137 - Failed to generate text with local model.
    This means that the script had an unknown error while trying to use a local model to generate text. The generation will fail, but the app will keep running. The local model may not be installed or inaccessible. Local models may also not be enabled, in which case this error can be ignored.

138 - Couldn't show failure notification.
    This means that the script failed to show a failure notification when an error occurred. The app will not fail.

139 - Couldn't show update notification.
    This means that the script failed to show an update notification when an update was available. The app will not fail.

140 - Failed to check for updates.
    This means that the script had an unknown error while accessing the releases page for the app. The app will not be able to find updates, but will not fail.

141 - Failed to prompt for administrator confirmation.
    This means that the script couldn't prompt the user to enter the password for the administrator account and couldn't run the command because of it.

142 - Dangerous command failed or was canceled.
    This means that the command run was declined by the user or that the command failed when it was run.

143 - Invalid timeout.
    This means that the script read a string from 'settings' that was not within a valid timeout range. The app will fallback to the timeout '15' (seconds) and will not fail. Timeout may be less than 5 or greater than 120.

144 - Invalid timeout format.
    This means that the script read a string from 'settings' that was not a valid timeout. The app will fallback to the timeout '15' (seconds) and will not fail. Timeout may not be an integer.

145 - Failed to parse timeout.
    This means that the script had an unknown error while reading the timeout from 'settings'. The app will fallback to the timeout '15' (seconds) and will not fail.

146 - Settings file not found.
    This means that the 'settings' file does not exist. The app will fallback to default configurations and will not fail.

147 - Permission denied reading settings file.
    This means that the script doesn't have permission to read the 'settings' file. The app will fallback to default configurations and will not fail.

148 - Failed to load settings file.
    This means that the script had an unknown error while reading the 'settings' file. The app will fallback to default configurations and will not fail.

149 - Local Model API Timeout.
    This means that the local model API did not respond before the maximum time allowed for generation was reached. The generation will fail, but the app will keep running.

150 - Failed to parse truncation length.
    This means that the script had an unknown error while reading the truncation length from 'settings'. The app will fallback to the default truncation length and will not fail.

151 - Invalid max turns value.
    This means that the script read a value from 'settings' for the max turns that was not a valid integer greater than 0. The app will not fail, but will use the default max turns.

152 - Failed to parse max turns.
    This means that the script had an unknown error while reading the max turns from 'settings'. The app will fallback to the default max turns and will not fail.

153 - Invalid max messages value.
    This means that the script read a value from 'settings' for the max messages that was not a valid integer greater than 0. The app will not fail, but will use the default max messages.

154 - Failed to parse max messages.
    This means that the script had an unknown error while reading the max messages from 'settings'. The app will fallback to the default max messages and will not fail.

155 - Failed to parse first launch setting.
    This means that the script had an unknown error while reading the first launch setting from 'settings'. The app will fallback to the default 'true' and will not fail.

156 - Invalid window scaling multiplier value.
    This means that the script read a value from 'settings' for the window scaling multiplier that was not a valid decimal value greater than 0.1. The app will not fail, but will use the default window scaling multiplier.

157 - Failed to parse window scaling multiplier.
    This means that the script had an unknown error while reading the window scaling multiplier from 'settings'. The app will fallback to the default window scaling multiplier and will not fail.

158 - Invalid inactivity timeout value.
    This means that the script read a value from 'settings' for the inactivity timeout that was not a valid integer greater or equal to -1. The app will not fail, but will use the default inactivity timeout.

159 - Failed to parse inactivity timeout.
    This means that the script had an unknown error while reading the inactivity timeout from 'settings'. The app will fallback to the default inactivity timeout and will not fail.

# WARN (301+)

301 - Failed to properly retrieve update type preference.
    This means that the script failed to read the 'updates' file for update preference type. The app will fallback to the type 'release' and will not fail. The file may not exist or may be empty.

302 - Failed to properly retrieve current app version.
    This means that the script failed to read the 'version' file for the installed app version. The app will fallback to the version 'v0.0' and will not fail. The file may not exist or may be empty. The app may prompt the user to update their app.

303 - Failed to properly initialize Gemini API key.
    This means that the script failed to read the 'gemini_api_key' file for the user's Gemini API key. The app will not fail, but will be unable to use Gemini. The file may not exist or may be empty.

304 - Failed to properly initialize ChatGPT API key.
    This means that the script failed to read the 'chatgpt_api_key' file for the user's ChatGPT API key. The app will not fail, but will be unable to use ChatGPT. The file may not exist or may be empty.

305 - Failed to properly initialize Claude API key.
    This means that the script failed to read the 'claude_api_key' file for the user's Claude API key. The app will not fail, but will be unable to use Claude. The file may not exist or may be empty.

306 - Failed to properly initialize AI preference.
    This means that the script failed to read the 'ai_preference' file for the user's AI provider priority. The app will fallback to the order 'gemini, chatgpt, claude' and will not fail. The file may not exist or may be empty.

307 - Failed to properly initialize wake word.
    This means that the script failed to read the 'wake_word' file for the user's wake word. The app will fallback to the word 'computer' and will not fail. The file may not exist or may be empty.

308 - Failed to properly initialize OS version.
    This means that the script failed to read the 'os_version' file for the user's operating system. The app will fallback to auto-detecting the operating system and will not fail. Commands generated may not be correct based on the auto-detected operating system. The file may not exist or may be empty.

309 - No releases found on GitHub repository.
    This means that the releases page could not be found. The app will not be able to find updates, but will not fail.

310 - Failed to check for updates.
    This means that the script had an unknown error while accessing the releases page for the app. The app will not be able to find updates, but will not fail.

311 - Unrecognized AI model.
    This means that the script failed to understand the model choice read from the file 'ai_preferences'. The app will try the next model in line if it exists and will not fail. The model name may be spelled incorrectly.

312 - Failed to properly initialize API timeout.
    This means that the script failed to read the timeout from the 'settings' file. The app will fallback to the timeout '15' (seconds) and will not fail.

313 - Settings file is empty.
    This means that the 'settings' file exists but contains no data. The app will fallback to default configurations and will not fail.

314 - Failed to properly initialize manage_ollama setting.
    This means that the script failed to read the manage_ollama setting from the 'settings' file. The app will fallback to the default 'false' and will not fail.

315 - Failed to start Ollama.
    This means that the script failed to start Ollama for local model generation. The app will not fail and may continue. Ollama may not be installed.

316 - Failed to retrieve system scaling.
    This means that the app failed to retrieve the scaling setting from the system. The app will not fail, but windows and window content may be scaled incorrectly.

317 - Failed to properly initialize truncation length.
    This means that the script failed to read the truncation length from the 'settings' file. The app will fallback to the default '800' characters and will not fail.

318 - Failed to properly initialize max turns.
    This means that the script failed to read the max turns from the 'settings' file. The app will fallback to the default '10' and will not fail.

319 - Failed to properly initialize max messages.
    This means that the script failed to read the max messages from the 'settings' file. The app will fallback to the default '16' and will not fail.

320 - Failed to properly initialize first launch setting.
    This means that the script failed to read the first launch setting from the 'settings' file. The app will fallback to the default 'true' and will not fail.

321 - Failed to properly initialize window scaling multiplier.
    This means that the script failed to read the window scaling multiplier from the 'settings' file. The app will fallback to the default '1.0' and will not fail.

322 - Failed to properly initialize inactivity timeout.
    This means that the script failed to read the inactivity timeout from the 'settings' file. The app will fallback to the default '60' minutes and will not fail.
