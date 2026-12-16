using UnityEngine;

public class GrabWrist : MonoBehaviour
{
    public GameObject Puma;
    public GrabZone gz;

    public bool isGrab = false;
    public Transform[] targetPointsForward;
    public Transform[] targetPointsBack;
    public bool isBackPath = false;

    [HideInInspector]
    public Transform grabbedDetail;

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Detail_1") && gz.isTargetExist && !isGrab && !isBackPath)
        {
            // Делаем деталь дочерней к кисти и отключаем физику
            other.transform.SetParent(this.transform);
            Rigidbody rb = other.GetComponent<Rigidbody>();
            if (rb != null) rb.isKinematic = true;

            grabbedDetail = other.transform;
            isGrab = true;
            gz.isTargetExist = false;

            FollowPuma fp = Puma.GetComponentInChildren<FollowPuma>();
            FollowPumaIK ik = Puma.GetComponentInChildren<FollowPumaIK>();

            if (fp != null && ik != null && targetPointsForward != null && targetPointsForward.Length > 0)
            {
                fp.movePath = true;
                fp.angleColumn = 10f;
                ik.targetPoints = targetPointsForward;
                fp.targetPuma = targetPointsForward[0];
                ik.i = 0;
            }
        }
    }

    // Возврат манипулятора к зоне захвата после сброса детали
    public void DismissDetail()
    {
        FollowPuma fp = Puma.GetComponentInChildren<FollowPuma>();
        FollowPumaIK ik = Puma.GetComponentInChildren<FollowPumaIK>();

        if (fp != null && ik != null && targetPointsBack != null && targetPointsBack.Length > 0)
        {
            int startIndex = targetPointsBack.Length > 1 ? 1 : 0;
            ik.targetPoints = targetPointsBack;
            fp.targetPuma = targetPointsBack[startIndex];
            ik.i = startIndex;
            fp.angleColumn = 10f;
            fp.movePath = true;
        }
    }
}