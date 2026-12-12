import {Config} from '@remotion/cli/config';

// PNG frames keep the dark gradients smooth before the final encode.
Config.setVideoImageFormat('png');
Config.setOverwriteOutput(true);
