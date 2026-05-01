# <img src="custom_components/senquip_cloud/brand/icon.png" alt="Senquip" width="50" style="vertical-align:Left;" />  Senquip Cloud Integration for Home Assistant

[hacs-link]: https://hacs.xyz/

## Overview
Monitor Senquip devices using Home Assistant! This integration uses the Home Assistant Community Store (HACS) and the Senquip Cloud API to fetch device data.

The Senquip devices you wish to monitor must have a **Hosted** plan as they pull data from the Senquip Cloud API.

To configure the integration you will need to generate an API Key from **Account > API Access** on the Senquip Portal.

# Installation
### HACS (Recommended)

The [Home Assistant Community Store (HACS)](https://www.hacs.xyz/) is a custom integration that provides a UI to manage custom elements such as this Senquip integration in Home Assistant.
You first need to [install and configure](https://www.hacs.xyz/docs/use/) it before following these instructions below.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Senquip&repository=ha-senquip-cloud&category=Integration)

1. Go to **HACS > Integrations** in Home Assistant
2. Search and install **Senquip**
3. Restart Home Assistant

### Manual
1. Download the latest `.zip` from the [Releases](https://github.com/Senquip/ha-senquip-cloud/releases) page
2. Extract and copy `custom_components/senquip_cloud` into your HA `custom_components/` folder
3. Restart Home Assistant


## Contribute to this Integration

1. Open repository in Visual Studio Code devcontainer (Preferably with the "`Dev Containers: Clone Repository in Named Container Volume...`" option).
2. Run the `scripts/develop` to start HA.

