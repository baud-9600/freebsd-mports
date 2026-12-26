PORTNAME=	frigate-onnx-detector
DISTVERSION=	0.1.0
CATEGORIES=	misc

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	CUDA ONNX Runtime ZMQ detector sidecar for Frigate via Linuxulator
WWW=		https://docs.frigate.video/configuration/object_detectors/

LICENSE=	MIT

USES=		python:3.9+
NO_BUILD=	yes
NO_ARCH=	yes
USE_RC_SUBR=	frigate_detector

SUB_FILES=	pkg-message

PLIST_FILES=	libexec/frigate-onnx-detector.py \
		share/frigate-onnx-detector/README \
		share/frigate-onnx-detector/coco-80.txt

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/share/frigate-onnx-detector
	${INSTALL_SCRIPT} ${FILESDIR}/frigate-onnx-detector.py \
		${STAGEDIR}${PREFIX}/libexec/frigate-onnx-detector.py

post-install:
	${INSTALL_DATA} ${FILESDIR}/README \
		${STAGEDIR}${PREFIX}/share/frigate-onnx-detector/README
	${INSTALL_DATA} ${FILESDIR}/coco-80.txt \
		${STAGEDIR}${PREFIX}/share/frigate-onnx-detector/coco-80.txt

.include <bsd.port.mk>
