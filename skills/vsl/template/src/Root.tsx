import React from 'react';
import {Composition} from 'remotion';
import {Vsl, vslMetadata, VslProps} from './Vsl';
import example from '../props/vsl.json';

export const RemotionRoot: React.FC = () => (
	<Composition
		id="Vsl"
		component={Vsl}
		width={1920}
		height={1080}
		fps={30}
		durationInFrames={300}
		defaultProps={example as unknown as VslProps}
		calculateMetadata={vslMetadata}
	/>
);
