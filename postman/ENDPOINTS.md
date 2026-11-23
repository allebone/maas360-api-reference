# MaaS360 Web Services endpoint index (guide v10.91, 28 October 2026)

225 requests. ⚠️ = destructive. Page numbers refer to the reference guide.

## 01 · Authentication

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/auth-apis/auth/2.0/authenticate/customer/{{billingId}}` | Authenticate (Auth 2.0) — get auth + refresh token | 17 |
| `POST` | `/auth-apis/auth/2.0/refreshToken/customer/{{billingId}}` | Refresh Token (Auth 2.0) | 17 |
| `POST` | `/auth-apis/auth/1.0/authenticate/{{billingId}}` | Authenticate (v1, legacy) | 14 |

## 02 · Device

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/device-apis/devices/1.0/search/{{billingId}}` | Basic Search (v1) | 28 |
| `GET` | `/device-apis/devices/2.0/search/customer/{{billingId}}` | Basic Search (v2) | 31 |
| `POST` | `/device-apis/api/customer/{{billingId}}/1.0/devices/search` | Device Advanced Search API | 35 |
| `GET` | `/device-apis/devices/1.0/core/{{billingId}}` | Get Core Attributes | 41 |
| `GET` | `/device-apis/devices/1.0/summary/{{billingId}}` | Get Summary Attributes | 43 |
| `GET` | `/device-apis/devices/1.0/hardwareInventory/{{billingId}}` | Get Hardware Inventory | 48 |
| `GET` | `/device-apis/devices/1.0/identity/{{billingId}}` | Get Device Identity Attributes | 52 |
| `GET` | `/device-apis/devices/1.0/softwareInstalled/{{billingId}}` | Get Software Installed | 53 |
| `GET` | `/device-apis/devices/1.0/mdSecurityCompliance/{{billingId}}` | Get Security & Compliance Information for a Mobile Device | 55 |
| `GET` | `/device-apis/devices/1.0/getEnabledMaaS360Services/{{billingId}}` | Get Enabled MaaS360 Services for a Device | 59 |
| `GET` | `/device-apis/devices/1.0/mdNetworkInformation/{{billingId}}` | Get Network Information for a Mobile Device | 61 |
| `GET` | `/device-apis/devices/1.0/getPatchInformation/{{billingId}}` | Get Patch Information | 65 |
| `GET` | `/device-apis/devices/1.0/computerNetworkInformation/{{billingId}}` | Get Network Information for a Computer | 66 |
| `GET` | `/device-apis/devices/1.0/securityApplications/{{billingId}}` | Get Security Applications Information | 67 |
| `GET` | `/device-apis/devices/1.0/packageDistributionHistory/{{billingId}}` | Get Application Distributions | 70 |
| `GET` | `/device-apis/api/customer/{{billingId}}/1.0/devices/inactive/export` | Get Inactive Device Export Status | 71 |
| `GET` | `/device-apis/api/customer/{{billingId}}/1.0/devices/download/:downloadToken` | Download Inactive Device One-Time Backup | 73 |
| `GET` | `/device-apis/devices/1.0/cellularDataUsage/{{billingId}}` | Get Cellular Data Usage for a Device | 75 |
| `GET` | `/device-apis/devices/1.0/locationHistory/{{billingId}}` | Get Device Location History | 76 |
| `GET` | `/device-apis/devices/2.0/user-associations/customer/{{billingId}}` | Get Devices with Associated Users | 78 |
| `GET` | `/device-apis/devices/1.0/getGroups/{{billingId}}` | Get Groups for a Device | 80 |
| `GET` | `/device-apis/devices/1.0/deviceDataViews/{{billingId}}` | Get Relevant Data Views for a Device | 81 |
| `GET` | `/device-apis/devices/1.0/deviceActions/{{billingId}}` | Get Relevant Actions for a Device | 83 |
| `POST` | `/device-apis/devices/1.0/setDeviceName/{{billingId}}` | Set Device Name | 86 |

## 03 · Cloud Extender

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/device-apis/cloudExtender/1.0/getCEClusters/{{billingId}}` | Get Cloud Extender Clusters | 87 |
| `POST` | `/device-apis/cloudExtender/1.0/getCEClusterConfig/{{billingId}}` | Get Cloud Extender Cluster Configuration | 88 |
| `POST` | `/device-apis/cloudExtender/1.0/setCEClusterConfig/{{billingId}}` | Set Cloud Extender Cluster Config | 90 |
| `POST` | `/device-apis/cloudExtender/1.0/joinCECluster/{{billingId}}` | Join Cloud Extender Cluster | 91 |
| `POST` | `/device-apis/cloudExtender/1.0/updateCEClusterName/{{billingId}}` | Update Cloud Extender Cluster Name | 92 |
| `POST` | `/device-apis/cloudExtender/1.0/addNewCECluster/{{billingId}}` | Add a New Cloud Extender Cluster | 93 |

## 04 · Device Actions (V1)

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/device-apis/devices/1.0/assignUserToDevice/{{billingId}}` | Assign a user to a device | 95 |
| `POST` | `/device-apis/devices/1.0/setCustomAttributeValue/{{billingId}}` | Set Custom Attribute Value | 96 |
| `POST` | `/device-apis/devices/1.0/refreshDeviceInformation/{{billingId}}` | Refresh Device Information | 97 |
| `POST` | `/device-apis/devices/1.0/sendMessage/{{billingId}}` | Send Message | 98 |
| `POST` | `/device-apis/devices/1.0/locateDevice/{{billingId}}` | Locate Device | 99 |
| `POST` | `/device-apis/devices/1.0/lockDevice/{{billingId}}` | Lock Device | 100 |
| `POST` | `/device-apis/devices/1.0/resetDevicePasscode/{{billingId}}` | Reset Device Passcode | 101 |
| `POST` | `/device-apis/devices/1.0/changeDevicePolicy/{{billingId}}` | Change Device Policy | 102 |
| `POST` | `/device-apis/devices/1.0/changeRuleSet/{{billingId}}` | Change Compliance Ruleset | 103 |
| `POST` | `/device-apis/devices/1.0/selectiveWipeDevice/{{billingId}}` | ⚠️ Selective Wipe Device | 104 |
| `POST` | `/device-apis/devices/1.0/revokeSelectiveWipe/{{billingId}}` | Revoke Selective Wipe | 105 |
| `POST` | `/device-apis/devices/1.0/wipeDevice/{{billingId}}` | ⚠️ Wipe Device | 106 |
| `POST` | `/device-apis/devices/1.0/cancelPendingWipe/{{billingId}}` | Cancel Pending Wipe | 108 |
| `POST` | `/device-apis/devices/1.0/approveDeviceMessagingSystem/{{billingId}}` | Approve Device in Messaging System | 109 |
| `POST` | `/device-apis/devices/1.0/blockDeviceMessagingSystem/{{billingId}}` | Block Device in Messaging System | 110 |
| `POST` | `/device-apis/devices/1.0/removeDevice/{{billingId}}` | ⚠️ Remove Device | 111 |
| `POST` | `/device-apis/devices/1.0/removeDeviceMailboxServer/{{billingId}}` | ⚠️ Remove Device from Mailbox Server | 113 |
| `POST` | `/device-apis/devices/1.0/hideDevice/{{billingId}}` | ⚠️ Hide Device | 114 |
| `POST` | `/device-apis/devices/1.0/updateCert/{{billingId}}` | Update Device Certificate | 115 |
| `GET` | `/device-apis/devices/1.0/checkActionStatus/{{billingId}}` | Check Action Status | 116 |
| `GET` | `/device-apis/devices/1.0/searchActionHistory/{{billingId}}` | Search Action History (v1) | 117 |
| `GET` | `/device-apis/devices/2.0/searchActionHistory/{{billingId}}` | Search Action History (v2) | 119 |
| `POST` | `/device-apis/devices/2.0/customAttributes/customer/{{billingId}}` | Create New Device Custom Attribute | 121 |
| `GET` | `/device-apis/devices/2.0/customAttributes/customer/{{billingId}}` | Get All Device Custom Attributes for a Given Organization | 123 |
| `POST` | `/device-apis/devices/1.0/migrateToWorkProfile/{{billingId}}` | Migrate to Work Profile | 125 |
| `POST` | `/apple-api/devices/2.0/customer/{{billingId}}/device/:deviceId/action` | Mark Device as Lost | 126 |
| `POST` | `/apple-api/devices/2.0/customer/{{billingId}}/device/:deviceId/action` | Mark Device as Found | 127 |
| `POST` | `/apple-api/devices/2.0/customer/{{billingId}}/device/:deviceId/action` | Locate Device Marked as Lost | 128 |

## 05 · Device Actions (V2)

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/KIOSK_ENTER/device/:deviceCsn` | Kiosk Enter | 129 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/KIOSK_EXIT/device/:deviceCsn` | Kiosk Exit | 130 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/NOTIFY_DEVICE/device/:deviceCsn` | Notify | 130 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_LOCK/device/:deviceCsn` | Lock | 131 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_WIPE/device/:deviceCsn` | ⚠️ Wipe | 131 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_CLEARPWD/device/:deviceCsn` | Reset Password | 132 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SELECTIVE_WIPE/device/:deviceCsn` | ⚠️ Selective Wipe | 133 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_REVOKE_SELECTIVE_WIPE/device/:deviceCsn` | Revoke Selective Wipe | 133 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/ANDROID_CUSTOM_CMDS/device/:deviceCsn` | Custom Commands | 134 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SCHEDULE_OS_UPDATE/device/:deviceCsn` | OS Update | 134 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/QUARANTINE_DEVICE/device/:deviceCsn` | Quarantine Device | 135 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/REVOKE_QUARANTINE_DEVICE/device/:deviceCsn` | Revoke Quarantine Device | 136 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_AFW_REMOTE_REBOOT/device/:deviceCsn` | Reboot Action | 137 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SIGN_OUT/device/:deviceCsn` | Remote Sign-Out | 137 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SIGN_IN/device/:deviceCsn` | Remote Sign-In | 138 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/ENABLE_APP_CONFIG_FEEDBACK/device/:deviceCsn` | Enable app feedback | 139 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/DISABLE_APP_CONFIG_FEEDBACK/device/:deviceCsn` | Disable app feedback | 139 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/FORCE_APP_CONFIG_FEEDBACK/device/:deviceCsn` | Force app feedback | 140 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SET_DEVICE_NAME/device/:deviceCsn` | Set Device Name | 141 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_BUZZ_DEVICE/device/:deviceCsn` | Buzz Device | 142 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_ENABLE_DEBUG_MODE/device/:deviceCsn` | Enable Debug Mode | 143 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_COLLECT_LOGS/device/:deviceCsn` | Collect Logs | 144 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_REMOVE_PROFILE/device/:deviceCsn` | ⚠️ Remove Profile | 145 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_MESSAGE/device/:deviceCsn` | Send Message | 146 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/RDM_PUSH_ACTION/device/:deviceCsn` | Zebra custom XML | 147 |

## 06 · Device Enrollment

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/device-apis/devices/1.0/enrollDevice/{{billingId}}` | Create Device Enrollment | 147 |
| `GET` | `/device-apis/devices/1.0/manageDeviceEnrollments/{{billingId}}` | Manage Device Enrollments | 151 |
| `POST` | `/android-ws/api/customer/{{billingId}}/2.0/android-work/mdm-bulk-enrollment-config` | Android Device Enrollment for QR Code Generation | 153 |

## 07 · Groups

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/group-apis/group/1.0/groups/customer/{{billingId}}` | Get User & Device Groups | 156 |
| `GET` | `/device-apis/devices/1.0/searchByDeviceGroup/{{billingId}}` | Search Devices by Device Group (v1) | 158 |
| `GET` | `/device-apis/devices/2.0/searchByDeviceGroup/customer/{{billingId}}` | Search Devices by Device Group (v2) | 160 |
| `GET` | `/user-apis/user/1.0/searchByGroup/customer/{{billingId}}/groupIdentifier/:groupIdentifier` | Search Users by Group | 162 |
| `GET` | `/group-apis/group/1.0/distributions/customer/{{billingId}}/group/:group_identifier/type/:dist_type_integer` | Get Group level distributions | 164 |
| `GET` | `/group-apis/group/2.0/searchCriteria/customer/{{billingId}}` | Get Search Criteria Options | 166 |
| `POST` | `/group-apis/group/2.0/deviceGroups/customer/{{billingId}}` | Create Device Groups | 168 |
| `POST` | `/group-apis/group/1.0/userGroups/customer/{{billingId}}` | Create User Groups | 171 |
| `PUT` | `/group-apis/group/2.0/deviceGroupRefreshRequest/customer/{{billingId}}` | Create Device Group Refresh Request | 173 |

## 08 · Group Actions

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_SCHEDULE_OS_UPDATE/group/:groupId` | OS Update | 175 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/MDM_AFW_REMOTE_REBOOT/group/:groupId` | Reboot Action | 177 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/KIOSK_ENTER/group/:groupId` | Kiosk Enter | 178 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/KIOSK_EXIT/group/:groupId` | Kiosk Exit | 179 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/RDM_PUSH_ACTION/group/:groupId` | Zebra XML commands | 179 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/ANDROID_CUSTOM_CMDS/group/:groupId` | Custom Commands | 180 |

## 09 · My WatchList

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/device-apis/devices/1.0/getWatchLists/{{billingId}}` | Get WatchLists | 182 |
| `GET` | `/device-apis/devices/1.0/searchByWatchList/{{billingId}}` | Search by WatchList | 183 |

## 10 · Policy

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/device-apis/devices/1.0/policies/{{billingId}}` | Get Relevant Policies for a Service | 185 |
| `GET` | `/policymgmt-apis/policies/2.0/enabledServices/customer/{{billingId}}/:policyName` | Get Enabled Services in a Persona Policy | 186 |

## 11 · Compliance Rules

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/device-apis/devices/1.0/searchComplianceEvents/{{billingId}}` | Search Compliance Events | 187 |

## 12 · Applications

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/application-apis/installedApps/1.0/search/{{billingId}}` | Search Installed Apps | 189 |
| `GET` | `/application-apis/applications/1.0/search/{{billingId}}` | Search Apps (v1) | 191 |
| `GET` | `/application-apis/applications/2.0/search/customer/{{billingId}}` | Search Apps (v2) | 194 |
| `GET` | `/applications/2.0/apps/customer/{{billingId}}` | Find Apps | 197 |
| `GET` | `/application-apis/applications/1.0/getAppDetails/{{billingId}}` | Get App Details (v1) | 200 |
| `GET` | `/application-apis/applications/2.0/getAppDetails/customer/{{billingId}}` | Get App Details (v2) | 203 |
| `GET` | `/applications/2.0/appDetails/customer/{{billingId}}` | App Details | 206 |
| `GET` | `/application-apis/applications/1.0/searchDistributions/{{billingId}}` | Search App Distributions (v1) | 209 |
| `GET` | `/application-apis/applications/2.0/searchDistributions/{{billingId}}` | Search App Distributions (v2) | 211 |
| `POST` | `/application-apis/applications/1.0/addAndReplaceScreenshots/{{billingId}}` | Add and Replace Screenshots (v1) | 213 |
| `POST` | `/application-apis/applications/2.0/addAndReplaceScreenshots/customer/{{billingId}}` | Add and Replace Screenshots (v2) | 214 |
| `POST` | `/applications/2.0/appScreenshots/customer/{{billingId}}` | App Screenshots | 215 |
| `GET` | `/application-apis/applications/1.0/getAppDistributionByDevice/{{billingId}}` | Get App Distribution Details by Device | 216 |
| `POST` | `/application-apis/applications/1.0/distributeApp/{{billingId}}` | Distribute App | 218 |
| `POST` | `/application-apis/applications/1.0/deleteApp/{{billingId}}` | ⚠️ Delete App | 219 |
| `POST` | `/application-apis/applications/1.0/upgradeApp/{{billingId}}` | Upgrade App (apps smaller than 50 MB) | 221 |
| `POST` | `/application-apis/applications/1.0/upgradeAppPlus/{{billingId}}` | Upgrade App (apps larger than 50 MB) | 223 |
| `POST` | `/application-apis/applications/1.0/markAsPrimary/{{billingId}}` | Mark App as Primary | 225 |
| `POST` | `/application-apis/applications/1.0/updateProvisioningProfile/{{billingId}}` | Update Provisioning Profile | 226 |
| `POST` | `/application-apis/applications/1.0/stopAppDistribution/{{billingId}}` | Stop App Distribution | 227 |
| `POST` | `/application-apis/applications/1.0/addITunesApp/{{billingId}}` | Add iTunes App Store App (v1) | 228 |
| `POST` | `/application-apis/applications/2.0/addITunesApp/customer/{{billingId}}` | Add iTunes App Store App (v2) | 233 |
| `POST` | `/application-apis/applications/1.0/addIOSEnterpriseApp/{{billingId}}` | Add iOS Enterprise App (apps smaller than 50 MB) | 238 |
| `POST` | `/application-apis/applications/1.0/addIOSEnterpriseAppPlus/{{billingId}}` | Add iOS Enterprise App (apps more than 50 MB) | 240 |
| `GET` | `/application-apis/applications/1.0/appUploadRequestStatus/{{billingId}}` | Enterprise App Upload Request Status | 242 |
| `POST` | `/application-apis/applications/1.0/addPlayApp/{{billingId}}` | Add Google Play App (v1) | 243 |
| `POST` | `/application-apis/applications/2.0/addPlayApp/customer/{{billingId}}` | Add Google Play App (v2) | 245 |
| `POST` | `/application-apis/applications/1.0/addAndroidEnterpriseApp/{{billingId}}` | Add Android Enterprise App (apps smaller than 50 MB) | 248 |
| `POST` | `/application-apis/applications/1.0/addAndroidEnterpriseAppPlus/{{billingId}}` | Add Android Enterprise App (apps larger than 50 MB) | 250 |
| `POST` | `/application-apis/macApps/2.0/addMacAppStoreApp/customer/{{billingId}}` | Add Mac App Store App | 252 |
| `POST` | `/application-apis/winApps/2.0/addWindowsDependency/customer/{{billingId}}` | Add Windows Dependency | 255 |
| `POST` | `/application-apis/winApps/2.0/addWindowsEnterpriseApp/customer/{{billingId}}` | Add Windows Enterprise App | 256 |
| `POST` | `/application-apis/winApps/2.0/addWindowsEnterpriseEXEApp/customer/{{billingId}}` | Add Windows EXE App | 258 |
| `POST` | `/application-apis/winApps/2.0/addWindowsEnterpriseMSIApp/customer/{{billingId}}` | Add Windows MSI App | 260 |
| `POST` | `/application-apis/winApps/2.0/addWinStoreApp/customer/{{billingId}}` | Add Windows Store App | 262 |
| `DELETE` | `/application-apis/winApps/2.0/deleteWindowsDependency/customer/{{billingId}}` | ⚠️ Delete Windows Dependency | 264 |
| `GET` | `/application-apis/winApps/2.0/downloadWindowsDependency/customer/{{billingId}}` | Download Windows Dependency | 265 |
| `GET` | `/applications-api/applications/2.0/getCategoryList/customer/{{billingId}}` | Get Category List | 266 |
| `POST` | `/applications-api/applications/2.0/markAppAsFeatured/customer/{{billingId}}` | Mark App as Featured | 267 |
| `POST` | `/applications/2.0/featuredApp/customer/{{billingId}}` | Featured App | 269 |
| `DELETE` | `/applications-api/applications/2.0/deleteReview/customer/{{billingId}}` | ⚠️ Delete User Review and Update Rating | 271 |
| `GET` | `/application-apis/applications/2.0/getFeaturedAppsAndBundles/customer/{{billingId}}` | List Featured Apps and Bundles Info | 272 |
| `GET` | `/application-apis/applications/2.0/getBundlesWithApps/customer/{{billingId}}` | List Apps Bundles with their Apps Info | 274 |
| `GET` | `/application-apis/applications/2.0/getAllReviews/customer/{{billingId}}` | Fetch All the Reviews | 276 |
| `POST` | `/application-apis/winApps/2.0/addWindowsEnterpriseScripts/customer/{{billingId}}` | Windows Scripts Upload | 277 |
| `POST` | `/application-apis/winApps/2.0/addWindowsEnterpriseDownloadableFiles/customer/{{billingId}}` | Windows Downloadable Add | 278 |
| `POST` | `/application-apis/applications/2.0/updateAppInfo/customer/{{billingId}}` | Update App Info (V2) | 279 |

## 13 · Application Publication Workflow (partners)

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/application-apis/appApproval/2.0/enableAppPartner/customer/{{billingId}}/vendor/:vendorOfferingId` | Enable App Review Vendor | 281 |
| `GET` | `/application-apis/appApproval/2.0/getAppsPendingReview/customer/{{billingId}}/vendor/:vendorOfferingId` | Get the List of App Events Pending for Review | 282 |
| `GET` | `/application-apis/appApproval/2.0/getAppDetailsForReview/customer/{{billingId}}/review/:reviewId` | Get Details of Each App that is Pending for Scan | 284 |
| `GET` | `/application-apis/appApproval/2.0/getAppBinaryForReview/customer/{{billingId}}/review/:reviewId` | Get Binary of the App Pending for Review | 286 |
| `POST` | `/application-apis/appApproval/2.0/submitAppReviewResults/customer/{{billingId}}/review/:reviewId` | Submit the App and Results of the Scan | 287 |

## 14 · User

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/user-apis/user/1.0/search/{{billingId}}` | Search Users | 290 |
| `POST` | `/user-apis/user/1.0/addUser/customer/{{billingId}}` | Add Local User Account | 292 |
| `PUT` | `/user-apis/user/1.0/editUser/customer/{{billingId}}/user/:user_identifier` | Edit a Local User Account | 295 |
| `POST` | `/group-apis/group/1.0/users/customer/{{billingId}}/group/:groupIdentifier` | Modify Users | 297 |
| `PUT` | `/user-apis/user/1.0/addGroups/customer/{{billingId}}/user/:user_identifier` | Add Groups to Local User Account | 298 |
| `DELETE` | `/user-apis/user/1.0/removeGroups/customer/{{billingId}}/user/:user_identifier` | ⚠️ Remove Groups from Local User Account | 299 |
| `GET` | `/user-apis/user/1.0/getADGroups/{{billingId}}` | Get AD Groups | 300 |
| `POST` | `/user-apis/user/1.0/billingID/{{billingId}}/user/:user/changePolicy` | Change Persona Policy | 301 |
| `POST` | `/user-apis/user/1.0/setCustomAttributes/{{billingId}}` | Set Custom Attribute Value for a User | 302 |
| `POST` | `/user-apis/user/1.0/updateUserCert/{{billingId}}` | Update User Certificate | 303 |
| `GET` | `/user-apis/user/1.0/userAttributes/{{billingId}}` | Get User Custom Attributes | 304 |
| `DELETE` | `/user-apis/user/2.0/users/customer/{{billingId}}/user/:userIdentifier` | ⚠️ Delete User | 305 |
| `GET` | `/user-apis/user/2.0/deleteUserStatus/customer/{{billingId}}/user/:userIdentifier` | Delete User Status | 306 |

## 15 · User Actions

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/NOTIFY_USER_EMAIL/user/:userId` | Notify an user via email | 307 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/NOTIFY_USER_SMS/user/:userId` | Notify an user via sms | 308 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/QUARANTINE_USER/user/:userId` | Quarantine an user | 308 |
| `POST` | `/{{actionApiBasePath}}/actions/1.0/customer/{{billingId}}/action/REVOKE_QUARANTINE_USER/user/:userId` | Revoke Quarantine an user | 310 |

## 16 · Administrator

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/account-provisioning/administrator/1.0/createAdministrator/{{billingId}}` | Create Administrator | 312 |
| `GET` | `/account-provisioning/account/1.0/checkAdminAccountAvailability/{{billingId}}` | Check Administrator Account Availability | 314 |
| `POST` | `/account-provisioning/administrator/1.0/deactivateAdminbyEmailAddress/{{billingId}}` | ⚠️ Deactivate Administrator | 315 |

## 17 · Account

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/account-provisioning/account/1.0/createCustomerAccount/{{billingId}}` | Provision New Customer Account | 316 |
| `POST` | `/account-provisioning/account/1.0/checkAccountNameAvailability/{{billingId}}` | Check Account Name Availability | 318 |
| `POST` | `/account-provisioning/account/1.0/convertToCustomer/{{billingId}}` | Convert Trial into Customer Account | 319 |
| `POST` | `/account-provisioning/account/1.0/expireAccount/{{billingId}}` | ⚠️ Expire an Account | 320 |
| `POST` | `/account-provisioning/account/1.0/extendAccount/{{billingId}}` | Extend Trial Account | 321 |
| `GET` | `/account-provisioning/account/1.0/searchCustomers/{{billingId}}` | Get Customer Accounts | 322 |
| `POST` | `/account-provisioning/account/1.0/getCustomerConfig/{{billingId}}` | Get Customer Account Configuration | 324 |
| `POST` | `/account-provisioning/account/1.0/setCustomerConfig/{{billingId}}` | Set Customer Account Configuration | 326 |
| `POST` | `/provisioning-apis/provisioning/1.0/getSignedCSR/{{billingId}}` | Sign Apple MDM CSR request | 328 |
| `POST` | `/provisioning-apis/provisioning/1.0/uploadAppleMDMCert/{{billingId}}` | Upload Apple MDM Certificate | 329 |
| `GET` | `/provisioning-apis/provisioning/1.0/getDeviceEnrollSettings/{{billingId}}` | Get Device Enrollment Settings | 330 |
| `POST` | `/provisioning-apis/provisioning/1.0/configureDeviceEnrollSettings/{{billingId}}` | Configure Device Enrollment Settings | 331 |
| `POST` | `/account-provisioning/account/1.0/createPartnerAccount/{{billingId}}` | Provision New Partner Account | 333 |
| `POST` | `/account-provisioning/account/1.0/getPartnerAccountConfig/{{billingId}}` | Get Partner Account Configuration | 335 |
| `POST` | `/account-provisioning/account/1.0/setPartnerAccountConfig/{{billingId}}` | Set Partner Account Configuration | 336 |
| `GET` | `/account-provisioning/service/1.0/getServicesInfo/{{billingId}}` | Get Customer’s Allowed Services | 338 |
| `POST` | `/account-provisioning/service/1.0/enableService/{{billingId}}` | Enable a Service for a Customer | 341 |
| `POST` | `/account-provisioning/service/1.0/disableService/{{billingId}}` | Disable a Service for a Customer | 344 |
| `GET` | `/account-provisioning/accountreporting/1.0/getUserReport/{{billingId}}` | Get User’s Enabled Services | 347 |

## 18 · Reporting

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/reporting-apis/bi/1.0/getDashboards/{{billingId}}` | Get List of Dashboards | 350 |
| `GET` | `/reporting-apis/bi/1.0/getReport/{{billingId}}/:dashboardCode` | Get Report List For A Dashboard | 351 |
| `GET` | `/reporting-apis/bi/1.0/download/{{billingId}}/:dashboardCode` | Download Report Details | 352 |

## 19 · Admin Audit

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/account-provisioning/administrator/1.0/getAdminLoginReports/customer/{{billingId}}` | Get Admin Login Reports | 361 |
| `GET` | `/account-provisioning/roles/1.0/getRolesAudit/customer/{{billingId}}` | Get Roles Audit | 362 |
| `GET` | `/account-provisioning/service/1.0/getServicesAudit/customer/{{billingId}}` | Get Services Audit | 363 |
| `GET` | `/account-provisioning/settings/1.0/getDeploymentSettingsAudit/customer/{{billingId}}` | Get Deployment Settings Audit | 364 |
| `GET` | `/account-provisioning/settings/1.0/getLoginSettingsAudit/customer/{{billingId}}` | Get Login Settings Audit | 366 |
| `GET` | `/account-provisioning/settings/1.0/getNotificationSettingsAudit/customer/{{billingId}}` | Get Notifications Settings Audit | 368 |
| `GET` | `/group-apis/group/1.0/getGroupAudit/customer/{{billingId}}` | Get User/Device Group Changes Audit | 369 |
| `GET` | `/account-provisioning/administrator/1.0/getAdminChangesAudit/customer/{{billingId}}` | Get Admin Changes Audit | 371 |
| `GET` | `/policymgmt-apis/policies/2.0/getPolicyChangesAudit/customer/{{billingId}}` | Get Audit of Policy Changes | 373 |
| `GET` | `/rule-apis/rules/1.0/getRuleSetAudit/customer/{{billingId}}` | Get Audit of Ruleset Changes | 375 |

## 20 · Alerts

| Method | Path | Name | Page |
|---|---|---|---|
| `POST` | `/alert-apis/alerts/2.0/alerts/customer/{{billingId}}` | Create Alert | 377 |

## 21 · Platform-Specific APIs

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/mac-apis/mac-app-services/v1/generic/customer/{{billingId}}/macAppVersions/:APPS_REQUIRED` | Get GA or Beta Version Details of Mac Apps | 380 |
| `GET` | `/mac-apis/mac-app-services/v1/generic/customer/{{billingId}}/macApp/:AGENT_TYPE/download` | Get Download Location of Mac Apps | 382 |
| `POST` | `/ios-apis/ios-ws/1.0/setDeviceManagedSettings/{{billingId}}` | Set Managed Settings in an iOS Device (v1) - Deprecated | 383 |
| `POST` | `/apple-apis/devices/2.0/setDeviceManagedSettings/customer/{{billingId}}` | Set Managed Settings in an iOS Device (v2) | 384 |
| `GET` | `/apple-api/dep/2.0/customer/{{billingId}}/token/:tokenID` | Get Status of DEP Token | 385 |
| `GET` | `/apple-api/vpp/2.0/token/customer/{{billingId}}/tokenId/:tokenid` | Get Status of VPP Token | 387 |

## 22 · Cisco ISE Integration

| Method | Path | Name | Page |
|---|---|---|---|
| `GET` | `/ciscoise/mdminfo` | MDM Server Info | 354 |
| `GET` | `/ciscoise/devices` | MDM Device Attributes Query | 355 |
| `POST` | `/ciscoise/batchdevices` | MDM Device Attributes Query (POST version) | 357 |
| `POST` | `/ciscoise/action` | MDM Action | 359 |
| `PUT` | `/ciscoise/sendmessage` | Send Message (Messaging) | 360 |
