using UnityEngine;

public class GrabZone : MonoBehaviour
{
    public GameObject Puma;
    public GrabWrist gw;
    public bool isTargetExist = false;

    private Transform currentTarget;

    void OnTriggerEnter(Collider other)
    {
        TryAssignTarget(other);
    }

    void OnTriggerStay(Collider other)
    {
        if (!isTargetExist)
        {
            TryAssignTarget(other);
            return;
        }

        if (other.CompareTag("Detail_1") && other.transform == currentTarget && !gw.isGrab && !gw.isBackPath)
        {
            FollowPumaIK ik = Puma.GetComponentInChildren<FollowPumaIK>();
            if (ik != null && ik.targetPoints != null && ik.targetPoints.Length > 0)
            {
                ik.targetPoints[0] = other.transform;
            }
        }
    }

    void OnTriggerExit(Collider other)
    {
        // Если деталь уехала с зоны, а робот не успел её схватить — сбрасываем цель
        if (other.transform == currentTarget && !gw.isGrab)
        {
            currentTarget = null;
            isTargetExist = false;
            FollowPuma fp = Puma.GetComponentInChildren<FollowPuma>();
            if (fp != null) fp.movePath = false;
        }
    }

    private void TryAssignTarget(Collider other)
    {
        if (other.CompareTag("Detail_1") && !isTargetExist && !gw.isGrab && !gw.isBackPath)
        {
            FollowPuma fp = Puma.GetComponentInChildren<FollowPuma>();
            FollowPumaIK ik = Puma.GetComponentInChildren<FollowPumaIK>();

            if (fp != null && ik != null)
            {
                fp.movePath = true;
                fp.angleColumn = 10f;
                ik.targetPoints = new Transform[] { other.transform };
                fp.targetPuma = other.transform;
                ik.i = 0;

                currentTarget = other.transform;
                isTargetExist = true;
            }
        }
    }
}